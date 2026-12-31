#!/usr/bin/env python3
"""
Fase 3 (ART-23): Sintese aprofundada por causa (10 causas, 59 estudos-chave, 315 ideias, excluindo N0196 e N1376)
+ Comite de Critica (6 modelos de fronteira gratuitos de provedores distintos, advogado do diabo).
Usa exclusivamente o Roteador do free_pool (OpenRouter sempre excluido; custo zero).
Nao grava conclusoes no repositorio: escreve apenas em /tmp/fase3_resultado.json para criptografia e artifact.
"""
import json, os, re, sys, time, concurrent.futures as cf
from pathlib import Path

HERE = Path(__file__).resolve().parent          # coleta_v085/fase3
BASE = HERE.parent                              # coleta_v085
sys.path.insert(0, str(BASE))
from roteador import Roteador

EXCLUIR = {"N0196", "N1376"}
OUT_PATH = Path(os.environ.get("FASE3_OUT", "/tmp/fase3_resultado.json"))
BT_PATH = Path(os.environ.get("FASE3_BT_JSON", "/tmp/backtest_input.json"))

ROT = Roteador(Path("/tmp/roteador_fase3.json"), Path("/tmp/chamadas_fase3.jsonl"))

CAUSAS = {
    "externa_commodities": "Externa e Commodities",
    "fiscal_divida": "Fiscal e Dívida Pública",
    "cambio": "Câmbio e Reservas",
    "credito_bancos": "Crédito e Bancos",
    "juros_inflacao": "Juros e Inflação",
    "politica_instituicoes": "Política e Instituições",
    "choques_contagio": "Choques Globais e Contágio",
    "energia_clima_pandemia": "Energia, Clima e Choques de Oferta",
    "produtividade_estrutura": "Produtividade e Estrutura",
    "empresas_familias": "Empresas e Famílias",
}

def extract_json(txt):
    t = txt.strip()
    fence = chr(96) * 3
    m = re.search(fence + r"(?:json)?\s*(\{.*\})\s*" + fence, t, re.S)
    if m:
        t = m.group(1)
    else:
        i, j = t.find("{"), t.rfind("}")
        if i >= 0 and j > i:
            t = t[i:j + 1]
    d = json.loads(t)
    if not isinstance(d, dict) or len(d) < 3:
        raise ValueError("json curto")
    return d

def load_phase2():
    cand = {u["id"]: u for u in json.loads((BASE / "dados/candidatos.json").read_text())}
    for u in json.loads((BASE / "fase2/dados/candidatos_novos_fase2.json").read_text()):
        cand[u["id"]] = u
    cat = json.loads((BASE / "fase2/dados/catalogo_causas.json").read_text())
    front = json.loads((BASE / "fase2/dados/fronteira_fase2.json").read_text())
    ideias = json.loads((BASE / "fase2/dados/banco_ideias.json").read_text())
    return cand, cat, front, ideias

def build_cause_digest(cause_key, cand, cat, front, ideias):
    studies_txt = []
    for sid, entry in front.items():
        if sid in EXCLUIR:
            continue
        cs = (cat.get(sid) or {}).get("causas") or []
        if cause_key not in cs:
            continue
        meta = cand.get(sid, {})
        inds = []
        notes = []
        for lr in (entry.get("leituras") or {}).values():
            d = (lr or {}).get("dados") or {}
            for ind in (d.get("indicadores") or [])[:4]:
                nm = ind.get("nome") if isinstance(ind, dict) else str(ind)
                if nm:
                    inds.append(nm[:60])
            for an in (d.get("anotacoes") or [])[:3]:
                if isinstance(an, dict) and an.get("tipo") in ("mecanismo", "brasil", "ideia_indicador", "surpresa", "contradicao"):
                    notes.append(f"[{an.get('tipo')}] {str(an.get('texto',''))[:160]}")
        studies_txt.append(
            f"- {sid} ({meta.get('ano','')}) {str(meta.get('titulo',''))[:110]} | "
            f"Indicadores: {', '.join(list(dict.fromkeys(inds))[:6])} | "
            f"Notas: {' ; '.join(notes[:3])}"
        )
    ideas_txt = []
    for gkey, gval in ideias.items():
        if cause_key in gkey or gkey.startswith("cruzado:"):
            for it in (gval.get("ideias") or []):
                if isinstance(it, dict):
                    txt = str(it.get("texto", ""))
                    if cause_key in gkey or any(w in txt.lower() for w in cause_key.split("_")):
                        ideas_txt.append(f"[{it.get('tipo','')}] {txt[:200]}")
    return "\n".join(studies_txt[:14]), "\n".join(ideas_txt[:10])

def run_cause_synthesis(cause_key, cause_label, studies_str, ideas_str):
    prompt = (
        "Você é um economista-chefe sênior de macroeconomia global elaborando síntese técnica para um relatório "
        "institucional sobre indicadores antecedentes de recessão no Brasil (horizonte 24 a 48 meses).\n"
        f"Causa analisada: {cause_label} ({cause_key}).\n"
        "Evidências dos estudos-chave da Fase 2 (excluindo falências bancárias isoladas):\n"
        f"{studies_str[:5500]}\n\n"
        "Conexões do banco de ideias:\n"
        f"{ideas_str[:2500]}\n\n"
        "Responda APENAS com um JSON válido em português contendo as chaves:\n"
        '- "mecanismo_central": string (como essa causa gera recessões com 24 a 48 meses de antecedência, em linguagem clara e precisa)\n'
        '- "indicadores_chave_24_48m": lista de 4 a 6 strings (indicadores mensuráveis com dados públicos gratuitos)\n'
        '- "transmissao_brasil_agro": string (como isso afeta o Brasil, empresas, bancos, caixa e o agronegócio)\n'
        '- "pontos_cegos_e_falsos_positivos": string (limitações e situações em que o sinal engana)\n'
        '- "insight_diferencial": string (o achado mais contraintuitivo ou valioso desses estudos)'
    )
    d, label, prov, erros = ROT.pedir(
        prompt, extract_json, papel=f"sintese:{cause_key}",
        longo=False, max_tokens=1800, prazo_s=240, timeout=110
    )
    return cause_key, {"ok": d is not None, "modelo": label, "provedor": prov, "dados": d, "erros": erros[:4]}

def run_critic(idx, bt_summary_str, evitar_provs):
    angles = [
        "Rigor econométrico, overfitting, tamanho amostral (apenas 4 recessões CODACE ex-2020 no Brasil) e risco de data-snooping",
        "Economia política, dominância fiscal no Brasil (DBGG 83,6% PIB) e por que o modelo anual de emergentes deu peso negativo ao déficit fiscal em 24-48m (ilusão pró-cíclica)",
        "Quebra estrutural e mudança de regime: o Brasil de 2026 (reservas US$ 360 bi, câmbio flutuante, juros reais 8,4%, DSR famílias 28,9%) é comparável a 1999-2014?",
        "Falsos positivos, custos de decisão para CFOs/conselhos (proteger caixa cedo demais vs tarde demais) e calibração do limiar de Youden",
        "Choques não bancários e cegueira a gatilhos exógenos/estruturais (energia, clima, produtividade, comércio global, China/EUA)",
        "Leitura de dezembro de 2026 (ICR-BR percentil 72,5%): é exagero alarmista ou subestimação do risco para 2028-2030?"
    ]
    angle = angles[idx % len(angles)]
    prompt = (
        "Você integra o Comitê de Crítica (advogado do diabo) de um relatório institucional de nível banco de investimento global "
        "sobre indicadores antecedentes de recessão no Brasil (24 a 48 meses).\n"
        f"Seu foco crítico prioritário: {angle}.\n\n"
        "Resumo quantitativo verificado do backtest (dados públicos gratuitos: Banco Mundial, FMI, FED St. Louis, BCB SGS):\n"
        f"{bt_summary_str[:5000]}\n\n"
        "Seja implacável, técnico, construtivo e honesto. Responda APENAS com um JSON válido em português com as chaves:\n"
        '- "foco_critico": string\n'
        '- "concordancias": lista de 3 a 4 strings (o que de fato se sustenta nos dados)\n'
        '- "discordancias_e_falhas": lista de 4 a 5 strings (fraquezas metodológicas, riscos de viés, pontos contestáveis)\n'
        '- "indicadores_ou_mecanismos_faltantes": lista de 3 a 4 strings\n'
        '- "veredito_dez_2026": string (avaliação crítica sobre a leitura de dez/2026 — percentil 72,5%, DSR 28,92%, DBGG 83,61%, juro real 8,42% — para 2028-2030)\n'
        '- "nota_rigor_0_10": numero de 0 a 10\n'
        '- "recomendacoes_obrigatorias_relatorio": lista de 3 a 4 strings (ressalvas que o relatório final precisa deixar explícitas)'
    )
    d, label, prov, erros = ROT.pedir(
        prompt, extract_json, papel=f"critica:{idx+1}",
        longo=False, evitar_prov=evitar_provs, max_tokens=2000, prazo_s=240, timeout=110
    )
    return {"critic_id": idx + 1, "foco": angle, "ok": d is not None, "modelo": label, "provedor": prov, "dados": d, "erros": erros[:4]}

def main():
    t0 = time.time()
    cand, cat, front, ideias = load_phase2()
    bt = json.loads(BT_PATH.read_text()) if BT_PATH.exists() else {}
    bt_compact = {
        "em_panel": {
            "countries": bt.get("em_panel", {}).get("countries"),
            "period": bt.get("em_panel", {}).get("period"),
            "onsets_ex2020": bt.get("em_panel", {}).get("onsets_ex2020"),
            "top_univariate_24_48m": (bt.get("em_panel", {}).get("univariate") or [])[:12],
            "full_11var_24_48_ex2020": bt.get("em_panel", {}).get("full_11var_24_48_ex2020"),
            "full_11var_12_24_ex2020": bt.get("em_panel", {}).get("full_11var_12_24_ex2020"),
            "full_11var_24_48_all": bt.get("em_panel", {}).get("full_11var_24_48_all"),
            "pars_6var_24_48_ex2020": bt.get("em_panel", {}).get("pars_6var_24_48_ex2020"),
        },
        "brazil_monthly": bt.get("brazil_monthly", {}),
    }
    bt_str = json.dumps(bt_compact, ensure_ascii=False)

    print("Iniciando sintese de 10 causas em paralelo...", flush=True)
    sinteses = {}
    with cf.ThreadPoolExecutor(max_workers=5) as ex:
        futs = []
        for ck, cl in CAUSAS.items():
            s_str, i_str = build_cause_digest(ck, cand, cat, front, ideias)
            futs.append(ex.submit(run_cause_synthesis, ck, cl, s_str, i_str))
        for fut in cf.as_completed(futs):
            ck, res = fut.result()
            sinteses[ck] = res
            print(f"  Causa {ck:25s} -> ok={res['ok']} modelo={res['modelo']}", flush=True)

    print("Iniciando Comite de Critica (6 modelos de fronteira de provedores distintos)...", flush=True)
    criticas = []
    usados_prov = set()
    for i in range(6):
        res = run_critic(i, bt_str, usados_prov)
        if res["ok"] and res["provedor"]:
            usados_prov.add(res["provedor"])
        criticas.append(res)
        print(f"  Critico {i+1} -> ok={res['ok']} prov={res['provedor']} modelo={res['modelo']}", flush=True)

    out = {
        "gerado_em": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "duracao_s": round(time.time() - t0, 1),
        "sinteses_ok": sum(1 for v in sinteses.values() if v["ok"]),
        "criticas_ok": sum(1 for c in criticas if c["ok"]),
        "provedores_critica": sorted(usados_prov),
        "sinteses_por_causa": sinteses,
        "comite_critica": criticas,
    }
    OUT_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print(f"CONCLUIDO em {out['duracao_s']}s | sinteses={out['sinteses_ok']}/10 | criticas={out['criticas_ok']}/6", flush=True)
    return 0

if __name__ == "__main__":
    sys.exit(main())
