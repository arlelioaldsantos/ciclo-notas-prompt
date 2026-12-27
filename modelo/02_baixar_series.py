#!/usr/bin/env python3
"""Etapa 2: Baixa series publicas brasileiras (BCB SGS, IBGE SIDRA, IPEA) e globais (FRED CSV)
via APIs gratuitas sem chave, aplica a cronologia oficial CODACE de recessoes brasileiras,
e salva series brutas + painel mensal unificado."""
import io
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "resultado_modelo"
RAW_DIR = OUT_DIR / "series_brutas"
RAW_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; PesquisaEconomica/1.0)"}

CODACE_RECESSOES = [
    ("1995 (Crise do Mexico)", "1995-04-01", "1995-09-01", -2.8, False),
    ("1998-1999 (Crise Asiatica/Russa/Cambial)", "1998-01-01", "1999-03-01", -1.3, False),
    ("2001 (Crise Energetica/Argentina)", "2001-04-01", "2001-12-01", -1.3, False),
    ("2003 (Ajuste Pos-Eleitoral)", "2003-01-01", "2003-06-01", -1.3, False),
    ("2008-2009 (Crise Financeira Global)", "2008-10-01", "2009-03-01", -5.1, True),
    ("2014-2016 (Grande Recessao Brasileira)", "2014-04-01", "2016-12-01", -8.1, True),
    ("2020 (Choque da Pandemia)", "2020-01-01", "2020-06-01", -10.7, True),
]

BCB_SERIES = [
    (4189, "selic_anual", "monetaria_juros", "Taxa Selic acumulada no mes anualizada (% a.a.)"),
    (433, "ipca_mensal", "monetaria_juros", "IPCA variacao mensal (%)"),
    (189, "igpm_mensal", "monetaria_juros", "IGP-M variacao mensal (%)"),
    (3698, "cambio_ptax", "externo_cambio", "Taxa de cambio PTAX media mensal (R$/US$)"),
    (11752, "cambio_real_efetivo", "externo_cambio", "Indice da taxa de cambio efetiva real IPCA (jun/1994=100)"),
    (3546, "reservas_intl_usd", "externo_cambio", "Reservas internacionais conceito liquidez (US$ milhoes)"),
    (23079, "conta_corrente_12m_pib", "externo_cambio", "Transacoes correntes acumuladas 12m (% PIB)"),
    (13762, "divida_bruta_pib", "fiscal", "Divida bruta do governo geral (% PIB, metod. 2008)"),
    (4513, "divida_liquida_pib", "fiscal", "Divida liquida do setor publico (% PIB)"),
    (5793, "deficit_primario_12m_pib", "fiscal", "NFSP primario 12m (% PIB; positivo = deficit)"),
    (20622, "credito_total_pib", "credito_alavancagem", "Saldo das operacoes de credito do SFN (% PIB)"),
    (21082, "inadimplencia_total", "credito_alavancagem", "Inadimplencia da carteira de credito total (%)"),
    (21083, "inadimplencia_pj", "credito_alavancagem", "Inadimplencia PJ (%)"),
    (21084, "inadimplencia_pf", "credito_alavancagem", "Inadimplencia PF (%)"),
    (20714, "juros_credito_livre", "credito_alavancagem", "Taxa media de juros credito livre (% a.a.)"),
    (20786, "spread_bancario_total", "credito_alavancagem", "Spread medio das operacoes de credito (p.p.)"),
    (29037, "endividamento_familias", "credito_alavancagem", "Endividamento das familias com o SFN (% renda 12m)"),
    (29034, "comprometimento_renda_fam", "credito_alavancagem", "Comprometimento de renda das familias com dividas (%)"),
    (24364, "ibc_br_dessaz", "atividade_emprego", "IBC-Br dessazonalizado"),
    (28561, "prod_industrial_bcb", "atividade_emprego", "Indice de producao industrial geral"),
    (4393, "confianca_consumidor", "atividade_emprego", "Indice de confianca do consumidor"),
    (7341, "confianca_industria", "atividade_emprego", "Indice de confianca do empresario industrial (ICEI)"),
    (27574, "ic_br_commodities", "global_commodities", "Indice de Commodities Brasil (IC-Br)"),
]

IBGE_SERIES = [
    ("pib_trim_dessaz", "atividade_emprego", "PIB trimestral encadeado dessazonalizado (IBGE t/1621)",
     "https://apisidra.ibge.gov.br/values/t/1621/n1/all/v/584/p/all/c11255/90707", "quarterly"),
    ("desemprego_pnad", "atividade_emprego", "Taxa de desocupacao PNAD Continua mensal (IBGE t/6381)",
     "https://apisidra.ibge.gov.br/values/t/6381/n1/all/v/4099/p/all", "monthly"),
    ("prod_ind_pim_dessaz", "atividade_emprego", "Producao industrial PIM-PF dessazonalizada (IBGE t/8888)",
     "https://apisidra.ibge.gov.br/values/t/8888/n1/all/v/12607/p/all/c544/129314", "monthly"),
]

IPEA_SERIES = [
    ("termos_troca_ipea", "externo_cambio", "Indice de termos de troca Brasil (IPEA/FUNCEX12_TTR12)", "FUNCEX12_TTR12"),
    ("embi_brasil_ipea", "financeiro_ativos", "Risco-Pais EMBI+ Brasil pontos-base (IPEA, ate jul/2024)", "JPM366_EMBI366"),
]

FRED_SERIES = [
    ("us_curva_10y2y", "global_commodities", "Curva de juros EUA 10A-2A (FED St. Louis T10Y2Y)", "T10Y2Y"),
    ("us_curva_10y3m", "global_commodities", "Curva de juros EUA 10A-3M (FED St. Louis T10Y3M)", "T10Y3M"),
    ("us_fedfunds", "global_commodities", "Taxa basica de juros EUA Fed Funds (FED St. Louis)", "FEDFUNDS"),
    ("us_gs10", "global_commodities", "Juro longo EUA Treasury 10 anos (FED St. Louis GS10)", "GS10"),
    ("us_vix", "global_commodities", "Indice de volatilidade global VIX (FED St. Louis VIXCLS)", "VIXCLS"),
    ("us_spread_baa10y", "global_commodities", "Spread corporativo Baa sobre Treasury 10A (FED St. Louis BAA10YM)", "BAA10YM"),
    ("global_commodities_imf", "global_commodities", "Indice global de commodities (FED St. Louis PALLFNFINDEXM)", "PALLFNFINDEXM"),
    ("us_dolar_broad", "global_commodities", "Indice amplo do dolar americano (FED St. Louis DTWEXBGS)", "DTWEXBGS"),
]


def fetch_json_retry(url, retries=3, timeout=25):
    last_err = None
    for attempt in range(retries):
        try:
            r = requests.get(url, headers=HEADERS, timeout=timeout)
            if r.status_code == 200:
                return r.json()
            last_err = f"HTTP {r.status_code}"
        except Exception as e:
            last_err = str(e)
        time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(last_err)


def fetch_bcb(code):
    url = f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados?formato=json&dataInicial=01/01/1995&dataFinal=31/12/2026"
    try:
        data = fetch_json_retry(url)
    except Exception:
        data = []
        for y0 in range(1995, 2027, 8):
            y1 = min(y0 + 7, 2026)
            u = f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados?formato=json&dataInicial=01/01/{y0}&dataFinal=31/12/{y1}"
            try:
                part = fetch_json_retry(u, retries=2)
                if isinstance(part, list):
                    data.extend(part)
            except Exception:
                pass
    if not isinstance(data, list) or not data:
        raise RuntimeError("Resposta vazia")
    df = pd.DataFrame(data)
    df["date"] = pd.to_datetime(df["data"], format="%d/%m/%Y", errors="coerce")
    df["value"] = pd.to_numeric(df["valor"], errors="coerce")
    df = df.dropna(subset=["date", "value"]).sort_values("date")
    s = df.set_index("date")["value"].resample("MS").mean()
    return s


def fetch_ibge(url, freq):
    data = fetch_json_retry(url)
    if not isinstance(data, list) or len(data) < 2:
        raise RuntimeError("Resposta vazia IBGE")
    header = data[0]
    period_col = None
    for k, v in header.items():
        if k.endswith("C") and ("Trimestre" in str(v) or "Mês" in str(v) or "Mes" in str(v)):
            period_col = k
            break
    if not period_col:
        period_col = "D3C" if "D3C" in data[1] else "D2C"
    rows = []
    for item in data[1:]:
        p = str(item.get(period_col, "")).strip()
        v = pd.to_numeric(item.get("V"), errors="coerce")
        if pd.isna(v) or len(p) != 6 or not p.isdigit():
            continue
        yr, num = int(p[:4]), int(p[4:])
        mo = num * 3 if freq == "quarterly" else num
        if 1 <= mo <= 12:
            rows.append((pd.Timestamp(yr, mo, 1), float(v)))
    if not rows:
        raise RuntimeError("Nenhuma observacao valida IBGE")
    df = pd.DataFrame(rows, columns=["date", "value"]).drop_duplicates("date").sort_values("date")
    s = df.set_index("date")["value"].resample("MS").last()
    if freq == "quarterly":
        s = s.ffill(limit=2)
    return s


def fetch_ipea(sercodigo):
    url = f"http://www.ipeadata.gov.br/api/odata4/ValoresSerie(SERCODIGO='{sercodigo}')"
    data = fetch_json_retry(url, timeout=45)
    vals = data.get("value", []) if isinstance(data, dict) else []
    if not vals:
        raise RuntimeError("Resposta vazia IPEA")
    rows = []
    for x in vals:
        d = str(x.get("VALDATA") or "")[:10]
        v = x.get("VALVALOR")
        if d and v is not None:
            rows.append((d, float(v)))
    df = pd.DataFrame(rows, columns=["date", "value"])
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna().sort_values("date")
    df = df[df["date"] >= "1995-01-01"]
    s = df.set_index("date")["value"].resample("MS").mean()
    return s


def fetch_fred(fid):
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={fid}"
    raw_txt = None
    last_err = None
    for attempt in range(2):
        try:
            r = requests.get(url, headers=HEADERS, timeout=10)
            if r.status_code == 200 and len(r.text) > 50:
                raw_txt = r.text
                break
            last_err = f"HTTP {r.status_code}"
        except Exception as e:
            last_err = str(e)
        time.sleep(1.0)
    if raw_txt is None:
        cache_file = ROOT / "dados_entrada" / "fred_cache" / f"{fid}.csv"
        if cache_file.exists() and cache_file.stat().st_size > 50:
            raw_txt = cache_file.read_text(encoding="utf-8")
            print(f"[02] Aviso: FRED {fid} via cache local (API direta: {last_err})")
        else:
            raise RuntimeError(last_err)
    df = pd.read_csv(io.StringIO(raw_txt))
    df.columns = ["date", "value"]
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna().sort_values("date")
    df = df[df["date"] >= "1995-01-01"]
    return df.set_index("date")["value"].resample("MS").mean()


def main():
    series_map = {}
    status_rows = []

    def record(name, source, code, area, desc, fn):
        try:
            s = fn()
            s = s.dropna()
            if s.empty:
                raise RuntimeError("Serie vazia apos limpeza")
            series_map[name] = s
            s.to_frame(name).to_csv(RAW_DIR / f"{name}.csv", index_label="date")
            status_rows.append({
                "serie": name,
                "fonte": source,
                "codigo": str(code),
                "area": area,
                "descricao": desc,
                "status": "OK",
                "observacoes": int(len(s)),
                "inicio": s.index.min().strftime("%Y-%m-%d"),
                "fim": s.index.max().strftime("%Y-%m-%d"),
                "ultimo_valor": round(float(s.iloc[-1]), 4),
                "erro": "",
            })
            print(f"[02] OK   {name:28s} ({source} {code}) n={len(s):3d} {s.index.min():%Y-%m}..{s.index.max():%Y-%m} last={s.iloc[-1]:.3f}")
        except Exception as e:
            status_rows.append({
                "serie": name,
                "fonte": source,
                "codigo": str(code),
                "area": area,
                "descricao": desc,
                "status": "FALHA",
                "observacoes": 0,
                "inicio": "",
                "fim": "",
                "ultimo_valor": np.nan,
                "erro": str(e)[:180],
            })
            print(f"[02] FAIL {name:28s} ({source} {code}): {e}")

    for code, name, area, desc in BCB_SERIES:
        record(name, "BCB_SGS", code, area, desc, lambda c=code: fetch_bcb(c))
        time.sleep(0.15)

    for name, area, desc, url, freq in IBGE_SERIES:
        record(name, "IBGE_SIDRA", url.split("/t/")[1].split("/")[0], area, desc, lambda u=url, f=freq: fetch_ibge(u, f))
        time.sleep(0.2)

    for name, area, desc, code in IPEA_SERIES:
        record(name, "IPEA", code, area, desc, lambda c=code: fetch_ipea(c))
        time.sleep(0.2)

    for name, area, desc, fid in FRED_SERIES:
        record(name, "FRED", fid, area, desc, lambda f=fid: fetch_fred(f))
        time.sleep(0.15)

    all_max = max((s.index.max() for s in series_map.values()), default=pd.Timestamp("2026-12-01"))
    idx = pd.date_range("1995-01-01", all_max, freq="MS")
    panel = pd.DataFrame(index=idx)
    panel.index.name = "date"
    for name, s in series_map.items():
        panel[name] = s.reindex(idx)

    panel["codace_recessao_todas"] = 0
    panel["codace_recessao_grande"] = 0
    panel["codace_inicio_todas"] = 0
    panel["codace_inicio_grande"] = 0
    for nome, ini, fim, queda, grande in CODACE_RECESSOES:
        t0, t1 = pd.Timestamp(ini), pd.Timestamp(fim)
        panel.loc[(panel.index >= t0) & (panel.index <= t1), "codace_recessao_todas"] = 1
        if t0 in panel.index:
            panel.loc[t0, "codace_inicio_todas"] = 1
        if grande:
            panel.loc[(panel.index >= t0) & (panel.index <= t1), "codace_recessao_grande"] = 1
            if t0 in panel.index:
                panel.loc[t0, "codace_inicio_grande"] = 1

    panel.to_csv(OUT_DIR / "painel_mensal.csv")
    df_status = pd.DataFrame(status_rows)
    df_status.to_csv(OUT_DIR / "status_series.csv", index=False)
    ok_n = (df_status["status"] == "OK").sum()
    print(f"[02] Concluido: {ok_n}/{len(df_status)} series baixadas. Painel: {panel.shape}.")


if __name__ == "__main__":
    main()
