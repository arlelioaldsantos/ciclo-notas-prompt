#!/usr/bin/env python3
"""Etapa 4: Usa exclusivamente o pool de IAs gratuitas (src/free_pool.py) para redigir e revisar
resultado_modelo/relatorio_modelo.md em portugues claro para nao-macroeconomistas, sem nomes de
empresas, bancos, consultorias ou analistas, e ancorado nos numeros verificados da etapa 3."""
import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import free_pool

OUT_DIR = ROOT / "resultado_modelo"


def sanitizar_nomes(texto: str) -> str:
    substituicoes = {
        "Moody's": "mercado de credito corporativo dos EUA",
        "Moodys": "mercado de credito corporativo dos EUA",
        "FGV/IBRE": "CODACE",
        "FGV IBRE": "CODACE",
        "FGV": "CODACE",
        "JPMorgan": "mercado internacional",
        "JP Morgan": "mercado internacional",
    }
    for k, v in substituicoes.items():
        texto = texto.replace(k, v)
    return texto


def md_table(rows, cols):
    if not rows:
        return "_Sem dados._"
    header = "| " + " | ".join(cols) + " |"
    sep = "| " + " | ".join(["---"] * len(cols)) + " |"
    lines = [header, sep]
    for r in rows:
        vals = []
        for c in cols:
            v = r.get(c, "")
            if v is None or (isinstance(v, float) and pd.isna(v)):
                v = "N/D"
            vals.append(str(v).replace("|", "/"))
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


def main():
    res = json.loads((OUT_DIR / "resultados_modelo.json").read_text(encoding="utf-8"))
    map_est = json.loads((OUT_DIR / "mapeamento_estudos.json").read_text(encoding="utf-8")) if (OUT_DIR / "mapeamento_estudos.json").exists() else {}

    prompt_redacao = (
        "Voce e um economista experiente escrevendo um relatorio tecnico-executivo em portugues claro e didatico "
        "para diretores financeiros, conselheiros e executivos de empresas (que nao sao macroeconomistas com doutorado).\n"
        "REGRAS OBRIGATORIAS:\n"
        "1. Use SOMENTE os numeros reais fornecidos no JSON abaixo. Nunca invente ou arredonde de forma enganosa.\n"
        "2. SEJA HONESTO: onde o poder de previsao de 24 a 48 meses for fraco (por exemplo, AUC perto de 0,50 ou "
        "alarmes falsos altos ou poucos episodios de grande recessao na amostra), diga isso claramente e explique "
        "por que isso acontece (ex.: choques exogenos como 2020 e amostra curta pos-Plano Real).\n"
        "3. NUNCA cite nomes de bancos, empresas, consultorias, veiculos de imprensa ou analistas. "
        "Pode citar apenas orgaos publicos e comites oficiais: Banco Central, IBGE, IPEA, CODACE, FED (St. Louis).\n"
        "4. Nao mencione cores de graficos (os graficos sao em preto e cinza).\n"
        "5. Esta versao considera SOMENTE recessoes que comecaram na economia brasileira e por causa dela: 2001, 2003 e 2014-2016. Foram excluidas 1995, 1998-1999, 2008-2009 e a pandemia de 2020, por origem externa. Explique a mascara: os 48 meses antes de cada episodio externo e o proprio episodio foram retirados da conta. Diga que com apenas tres episodios domesticos os resultados tem limite forte de amostra pequena. Compare com a versao anterior usando a tabela comparacao_v1_v2.\n"
        "6. Estruture em 6 secoes curtas e claras: "
        "(1) Resumo Executivo e Leitura Atual do Brasil (Fim de 2026); "
        "(2) O que os 446 Estudos Mostraram; "
        "(3) Como o Modelo Funciona (sem jargao pesado); "
        "(4) O que Funcionou e o que Nao Funcionou (24-48m vs 12-24m); "
        "(5) Como o Modelo se Comportou nas Recessoes Passadas; "
        "(6) O que Isso Significa na Pratica para Decisoes de Caixa, Divida e Investimento.\n\n"
        "DADOS VERIFICADOS DO MODELO:\n" + json.dumps(res, ensure_ascii=False)[:11000]
    )

    draft_model, draft_txt = "fallback", ""
    try:
        draft_txt, draft_model = free_pool.chat(
            [
                {"role": "system", "content": "Escreva em portugues claro, didatico e rigoroso, sem nomes de bancos ou consultorias."},
                {"role": "user", "content": prompt_redacao},
            ],
            json_mode=False,
            max_tokens=3200,
        )
        print(f"[04] Rascunho gerado por {draft_model} ({len(draft_txt)} chars).")
    except Exception as e:
        print(f"[04] Falha ao gerar rascunho via pool: {e}")

    rev_model, final_narrative = draft_model, draft_txt
    if draft_txt:
        prompt_rev = (
            "Revise o relatorio abaixo garantindo: (a) clareza maxima para executivos sem doutorado em macroeconomia; "
            "(b) honestidade total sobre limitacoes e resultados fracos no horizonte de 24 a 48 meses; "
            "(c) ZERO nomes de bancos, empresas, consultorias ou imprensa; "
            "(d) fidelidade absoluta aos numeros do JSON de conferencia.\n\n"
            "JSON DE CONFERENCIA (resumo):\n" + json.dumps({
                "leitura_atual_2026": res["leitura_atual_2026"],
                "modelos_horizontes": res["modelos_horizontes"],
            }, ensure_ascii=False) + "\n\n"
            "TEXTO PARA REVISAR:\n" + draft_txt
        )
        try:
            rev_txt, rev_model = free_pool.chat(
                [
                    {"role": "system", "content": "Retorne apenas o texto revisado em Markdown limpo em portugues."},
                    {"role": "user", "content": prompt_rev},
                ],
                json_mode=False,
                max_tokens=3400,
                exclude_models=[draft_model],
            )
            if len(rev_txt.strip()) > 600:
                final_narrative = rev_txt.strip()
                print(f"[04] Revisao concluida por {rev_model} ({len(final_narrative)} chars).")
        except Exception as e:
            print(f"[04] Aviso na revisao via pool (mantendo rascunho): {e}")

    if not final_narrative:
        final_narrative = (
            "## Resumo Executivo\n\n"
            "Este relatorio consolida os resultados verificados do modelo de indicadores antecedentes "
            "de recessao para o Brasil (horizontes de 24 a 48 meses e comparacao com 12 a 24 meses). "
            "Consulte as tabelas verificadas abaixo."
        )

    final_narrative = sanitizar_nomes(final_narrative)

    t_modelos = md_table(
        res["modelos_horizontes"],
        ["horizonte", "validacao", "modelo", "auc", "acerto", "alarme_falso", "nsr", "meses_avaliados", "meses_positivos"],
    )
    t_comp = md_table(
        res["comparacao_v1_v2"],
        ["versao", "horizonte", "validacao", "modelo", "auc", "acerto", "alarme_falso"],
    )
    t_top = md_table(
        res["top_10_indicadores_loeo_24_48"],
        ["rotulo", "area", "loeo_auc_24_48", "is_auc_24_48", "is_nsr_24_48", "is_auc_12_24", "ultimo_valor", "percentil_risco_atual", "status_atual_2026"],
    )
    t_backtest = md_table(
        res["backtest_recessoes_domesticas"],
        ["modelo", "recessao", "inicio", "sinalizou", "antecedencia_meses", "pico", "meses_com_previsao_na_janela"],
    )
    t_alertas = md_table(
        res["leitura_atual_2026"]["indicadores_em_alerta"],
        ["rotulo", "area", "ultima_data", "ultimo_valor", "percentil_risco_atual"],
    )

    doc = (
        "# Modelo de Indicadores Antecedentes — Brasil, apenas recessoes de origem domestica (24 a 48 Meses)\n\n"
        f"_Periodo analisado: {res['periodo_painel']['inicio']} a {res['periodo_painel']['fim']} "
        f"({res['periodo_painel']['meses']} meses) | Base de literatura: {map_est.get('total_estudos', 446)} estudos | "
        f"Redacao/Revisao: pool de IAs gratuitas ({draft_model} / {rev_model})_\n\n"
        + final_narrative
        + "\n\n---\n\n"
        "## Anexos Numericos Verificados (Calculados em Python)\n\n"
        "### A. Desempenho v2 por Horizonte e Tipo de Validacao\n\n"
        + t_modelos
        + "\n\n### A2. Comparacao v1 (todas as recessoes) x v2 (so recessoes domesticas)\n\n"
        + t_comp
        + "\n\n### B. Top 10 Indicadores Individuais (24 a 48 Meses, leave-one-episode-out)\n\n"
        + t_top
        + "\n\n### C. Backtest nas Recessoes de Origem Domestica\n\n"
        + t_backtest
        + "\n\n### D. Indicadores em Zona de Alerta na Leitura Atual (Fim de 2026)\n\n"
        + t_alertas
        + "\n\n### E. Graficos Gerados (Preto e Cinza)\n\n"
        "- graficos/01_indice_composto_recessoes.png — Indice Composto (24-48m) e recessoes CODACE\n"
        "- graficos/02_probabilidade_probit_logit.png — Probabilidades fora da amostra (Logit e Probit)\n"
        "- graficos/03_ranking_indicadores_auc_nsr.png — Ranking dos indicadores por AUC fora da amostra\n"
        "- graficos/04_sinal_atual_brasil_2026.png — Termometro atual do Brasil (fim de 2026)\n"
        "- graficos/05_comparacao_horizontes.png — Comparacao entre horizontes (12-24m, 24-36m, 24-48m)\n"
    )

    (OUT_DIR / "relatorio_modelo.md").write_text(doc, encoding="utf-8")
    print(f"[04] Salvo resultado_modelo/relatorio_modelo.md ({len(doc)} chars).")


if __name__ == "__main__":
    main()
