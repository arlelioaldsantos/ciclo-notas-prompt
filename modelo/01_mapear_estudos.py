#!/usr/bin/env python3
"""Etapa 1: Usa exclusivamente o pool de IAs gratuitas (src/free_pool.py) para mapear os 446 estudos
extraidos em indicadores antecedentes candidatos (area, sinal esperado, antecedencia, serie brasileira)
e consolidar uma lista ranqueada."""
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import openpyxl
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import free_pool

OUT_DIR = ROOT / "resultado_modelo"
OUT_DIR.mkdir(parents=True, exist_ok=True)
XLSX_IN = ROOT / "dados_entrada" / "extracao_estudos.xlsx"

AREAS_PADRAO = [
    "monetaria_juros",
    "credito_alavancagem",
    "fiscal",
    "externo_cambio",
    "atividade_emprego",
    "global_commodities",
    "financeiro_ativos",
]


def load_studies():
    wb = openpyxl.load_workbook(XLSX_IN, read_only=True, data_only=True)
    ws_est = wb["Estudos"]
    headers_e = [str(c).strip() if c is not None else "" for c in next(ws_est.iter_rows(max_row=1, values_only=True))]
    estudos = []
    for row in ws_est.iter_rows(min_row=2, values_only=True):
        if not any(row):
            continue
        estudos.append(dict(zip(headers_e, row)))

    ws_ind = wb["Indicadores"]
    headers_i = [str(c).strip() if c is not None else "" for c in next(ws_ind.iter_rows(max_row=1, values_only=True))]
    indicadores = []
    for row in ws_ind.iter_rows(min_row=2, values_only=True):
        if not any(row):
            continue
        indicadores.append(dict(zip(headers_i, row)))

    ws_res = wb["Resumo por categoria"]
    headers_r = [str(c).strip() if c is not None else "" for c in next(ws_res.iter_rows(max_row=1, values_only=True))]
    resumo = []
    for row in ws_res.iter_rows(min_row=2, values_only=True):
        if not any(row):
            continue
        resumo.append(dict(zip(headers_r, row)))
    wb.close()
    return estudos, indicadores, resumo


def extract_json(text):
    if not text:
        return None
    text = text.strip()
    m = re.search(r"\{[\s\S]*\}", text)
    if m:
        try:
            return json.loads(m.group(0))
        except Exception:
            pass
    m2 = re.search(r"\[[\s\S]*\]", text)
    if m2:
        try:
            return json.loads(m2.group(0))
        except Exception:
            pass
    return None


def main():
    estudos, indicadores, resumo = load_studies()
    print(f"[01] Carregados {len(estudos)} estudos, {len(indicadores)} mencoes de indicadores, {len(resumo)} categorias.")

    by_cat = defaultdict(list)
    for row in indicadores:
        cat = str(row.get("categoria") or "outros").strip()
        by_cat[cat].append(row)

    cats_sorted = sorted(by_cat.keys(), key=lambda c: -len(by_cat[c]))
    batches = []
    cur_batch, cur_n = [], 0
    for c in cats_sorted:
        items = by_cat[c]
        if cur_batch and cur_n + len(items) > 130:
            batches.append(cur_batch)
            cur_batch, cur_n = [], 0
        cur_batch.append((c, items))
        cur_n += len(items)
    if cur_batch:
        batches.append(cur_batch)

    jobs = []
    batch_meta = []
    for idx, b in enumerate(batches):
        lines = []
        cats_in = []
        for c, items in b:
            cats_in.append(c)
            sample = items[:35]
            ind_counts = Counter(str(x.get("indicador") or "").strip().lower() for x in items if x.get("indicador"))
            leads = [str(x.get("antecedência (meses)") or "").strip() for x in items if x.get("antecedência (meses)")]
            sinais = [str(x.get("sinal") or "").strip() for x in items if x.get("sinal")]
            lines.append(
                f"CATEGORIA {c} (total={len(items)} mencoes): "
                f"top_indicadores={ind_counts.most_common(12)}; "
                f"sinais_amostra={sinais[:10]}; antecedencias_amostra={leads[:12]}"
            )
            for x in sample[:10]:
                t = str(x.get("título") or "")[:90]
                ind = str(x.get("indicador") or "")[:60]
                ant = str(x.get("antecedência (meses)") or "")
                lines.append(f"  - [{x.get('ano')}] {t} | ind={ind} | ant={ant}")
        prompt = (
            "Voce e um economista especializado em sistemas de alerta antecipado (early warning) de recessoes "
            "para economias emergentes comparaveis ao Brasil (horizonte alvo: 24 a 48 meses).\n"
            "Com base nas evidencias extraidas abaixo dos 446 estudos, mapeie os indicadores antecedentes "
            "padronizados mais relevantes para o Brasil.\n"
            f"Use APENAS uma destas areas: {', '.join(AREAS_PADRAO)}.\n"
            "Responda ESTRITAMENTE em JSON valido no formato:\n"
            '{"indicadores": [{"nome": "...", "area": "...", "sinal_esperado": 1 ou -1, '
            '"antecedencia_meses_tipica": "24-48" ou "12-24", "evidencia_24_48m": "alta|media|baixa", '
            '"serie_brasil_sugerida": "...", "justificativa_curta": "..."}]}\n'
            "Regra de sinal_esperado: +1 significa que ALTA do indicador antecipa recessao; "
            "-1 significa que QUEDA do indicador antecipa recessao.\n\n"
            + "\n".join(lines)
        )
        jobs.append([
            {"role": "system", "content": "Responda apenas JSON valido em portugues, sem texto fora do JSON."},
            {"role": "user", "content": prompt},
        ])
        batch_meta.append({"batch": idx + 1, "categorias": cats_in})

    print(f"[01] Enviando {len(jobs)} lotes para o pool de IAs gratuitas...")
    pool_results = free_pool.map_chat(jobs, json_mode=True, max_tokens=2000, max_workers=6)

    raw_mapped = []
    models_used = []
    for meta, res in zip(batch_meta, pool_results):
        if isinstance(res, Exception):
            print(f"[01] Lote {meta['batch']} falhou no pool: {res}")
            continue
        content, model_name = res
        models_used.append(model_name)
        parsed = extract_json(content)
        if isinstance(parsed, dict) and isinstance(parsed.get("indicadores"), list):
            for item in parsed["indicadores"]:
                if isinstance(item, dict) and item.get("nome"):
                    item["modelo_ia"] = model_name
                    item["lote"] = meta["batch"]
                    raw_mapped.append(item)
        elif isinstance(parsed, list):
            for item in parsed:
                if isinstance(item, dict) and item.get("nome"):
                    item["modelo_ia"] = model_name
                    item["lote"] = meta["batch"]
                    raw_mapped.append(item)
    print(f"[01] Pool gratuito extraiu {len(raw_mapped)} sugestoes de indicadores via {len(set(models_used))} modelos.")

    consolidated = []
    consol_model = "deterministico"
    if raw_mapped:
        compact = [
            {
                "nome": x.get("nome"),
                "area": x.get("area"),
                "sinal": x.get("sinal_esperado"),
                "ant": x.get("antecedencia_meses_tipica"),
                "ev24_48": x.get("evidencia_24_48m"),
                "serie": x.get("serie_brasil_sugerida"),
            }
            for x in raw_mapped[:80]
        ]
        resumo_str = json.dumps(resumo[:25], ensure_ascii=False)
        consol_prompt = (
            "Consolide e ranqueie os 20 melhores indicadores antecedentes para recessao/colapso no Brasil "
            "com foco em antecedencia de 24 a 48 meses, eliminando duplicatas e combinando os resultados dos lotes.\n"
            "Resumo das categorias nos 446 estudos:\n" + resumo_str + "\n\n"
            "Candidatos dos lotes:\n" + json.dumps(compact, ensure_ascii=False) + "\n\n"
            "Responda ESTRITAMENTE em JSON valido:\n"
            '{"ranking": [{"rank": 1, "indicador": "...", "area": "...", "sinal_esperado": 1 ou -1, '
            '"antecedencia_meses": "...", "evidencia_24_48m": "alta|media|baixa", '
            '"serie_publica_brasil": "...", "racional_economico": "..."}]}'
        )
        try:
            consol_txt, consol_model = free_pool.chat(
                [
                    {"role": "system", "content": "Responda apenas JSON valido em portugues."},
                    {"role": "user", "content": consol_prompt},
                ],
                json_mode=True,
                max_tokens=3000,
            )
            p = extract_json(consol_txt)
            if isinstance(p, dict) and isinstance(p.get("ranking"), list):
                consolidated = p["ranking"]
            print(f"[01] Consolidacao concluida por {consol_model}: {len(consolidated)} indicadores ranqueados.")
        except Exception as e:
            print(f"[01] Aviso na consolidacao via pool: {e}")

    cat_summary_clean = []
    for r in resumo:
        cat_summary_clean.append({
            "categoria": str(r.get("categoria") or ""),
            "estudos_duas_leituras": int(r.get("estudos (duas leituras concordam)") or 0),
            "estudos_uma_leitura": int(r.get("estudos (ao menos uma leitura)") or 0),
            "estudos_24_48m": int(r.get("estudos com antecedência de 24 a 48 meses") or 0),
            "antecedencia_mediana_meses": str(r.get("antecedência mediana informada (meses)") or "não informado"),
        })

    if not consolidated:
        for i, item in enumerate(raw_mapped[:25], 1):
            consolidated.append({
                "rank": i,
                "indicador": item.get("nome", ""),
                "area": item.get("area", "outros"),
                "sinal_esperado": item.get("sinal_esperado", 1),
                "antecedencia_meses": item.get("antecedencia_meses_tipica", "12-36"),
                "evidencia_24_48m": item.get("evidencia_24_48m", "media"),
                "serie_publica_brasil": item.get("serie_brasil_sugerida", ""),
                "racional_economico": item.get("justificativa_curta", ""),
            })

    out_json = {
        "total_estudos": len(estudos),
        "total_mencoes_indicadores": len(indicadores),
        "modelos_pool_usados": sorted(set(models_used + ([consol_model] if consol_model != "deterministico" else []))),
        "resumo_categorias": cat_summary_clean,
        "ranking_consolidado": consolidated,
        "mapeamento_bruto_lotes": raw_mapped,
    }
    (OUT_DIR / "mapeamento_estudos.json").write_text(json.dumps(out_json, ensure_ascii=False, indent=2), encoding="utf-8")

    df_rank = pd.DataFrame(consolidated)
    df_rank.to_csv(OUT_DIR / "indicadores_candidatos.csv", index=False)
    print(f"[01] Salvo resultado_modelo/mapeamento_estudos.json e indicadores_candidatos.csv ({len(df_rank)} linhas).")


if __name__ == "__main__":
    main()
