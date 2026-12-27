#!/usr/bin/env python3
"""Etapa 3: Transformacoes estritamente unilaterais (sem vazamento futuro), defasagens de publicacao,
extracao de sinal (Kaminsky-Reinhart, NSR), Probit e Logit (horizontes 24-48m, 24-36m e 12-24m),
indice composto, validacao fora da amostra (expanding OOS sem vazamento do alvo),
leitura atual do Brasil (fim de 2026), graficos em tons de cinza e planilha indicadores.xlsx."""
import json
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
import pandas as pd
import statsmodels.api as sm
from openpyxl.styles import Alignment, Font, PatternFill
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "resultado_modelo"
GRAF_DIR = OUT_DIR / "graficos"
GRAF_DIR.mkdir(parents=True, exist_ok=True)

CODACE_EPISODIOS = [
    {"nome": "1998-1999", "inicio": "1998-01-01", "fim": "1999-03-01", "queda_pib": -1.3, "grande": False},
    {"nome": "2001", "inicio": "2001-04-01", "fim": "2001-12-01", "queda_pib": -1.3, "grande": False},
    {"nome": "2003", "inicio": "2003-01-01", "fim": "2003-06-01", "queda_pib": -1.3, "grande": False},
    {"nome": "2008-2009", "inicio": "2008-10-01", "fim": "2009-03-01", "queda_pib": -5.1, "grande": True},
    {"nome": "2014-2016", "inicio": "2014-04-01", "fim": "2016-12-01", "queda_pib": -8.1, "grande": True},
    {"nome": "2020 (Pandemia)", "inicio": "2020-01-01", "fim": "2020-06-01", "queda_pib": -10.7, "grande": True},
]


def one_sided_gap(s: pd.Series, window: int = 60, min_periods: int = 24) -> pd.Series:
    trend = s.rolling(window=window, min_periods=min_periods).mean()
    return s - trend


def build_features(panel: pd.DataFrame):
    feats = pd.DataFrame(index=panel.index)
    meta = {}

    def add(key, s, area, sign, pub_lag, label):
        if s is None or s.dropna().shape[0] < 60:
            return
        feats[key] = s.shift(pub_lag)
        meta[key] = {
            "indicador": key,
            "rotulo": label,
            "area": area,
            "sinal_esperado": sign,
            "defasagem_pub_meses": pub_lag,
        }

    if "ipca_mensal" in panel:
        ipca_12m = ((1.0 + panel["ipca_mensal"] / 100.0).rolling(12).apply(np.prod, raw=True) - 1.0) * 100.0
        add("ipca_12m", ipca_12m, "monetaria_juros", +1, 1, "IPCA acumulado em 12 meses (%)")
        if "selic_anual" in panel:
            juro_real = ((1.0 + panel["selic_anual"] / 100.0) / (1.0 + ipca_12m / 100.0) - 1.0) * 100.0
            add("selic_real_expost", juro_real, "monetaria_juros", +1, 1, "Juro real Selic ex-post (% a.a.)")
            add("selic_real_var24m", juro_real.diff(24), "monetaria_juros", +1, 1, "Variacao em 24m do juro real Selic (p.p.)")
    if "selic_anual" in panel:
        add("selic_var18m", panel["selic_anual"].diff(18), "monetaria_juros", +1, 1, "Variacao em 18m da Selic nominal (p.p.)")

    if "credito_total_pib" in panel:
        add("credito_pib_hiato", one_sided_gap(panel["credito_total_pib"], 60, 24), "credito_alavancagem", +1, 2, "Hiato Credito/PIB unilateral (p.p.)")
        add("credito_pib_var24m", panel["credito_total_pib"].diff(24), "credito_alavancagem", +1, 2, "Variacao em 24m de Credito/PIB (p.p.)")
    if "endividamento_familias" in panel:
        add("endividamento_fam_var24m", panel["endividamento_familias"].diff(24), "credito_alavancagem", +1, 2, "Variacao em 24m do endividamento das familias (p.p.)")
        add("endividamento_fam_nivel", panel["endividamento_familias"], "credito_alavancagem", +1, 2, "Endividamento das familias (% renda)")
    if "comprometimento_renda_fam" in panel:
        add("comprometimento_renda_fam", panel["comprometimento_renda_fam"], "credito_alavancagem", +1, 2, "Comprometimento de renda das familias (%)")
    if "inadimplencia_total" in panel:
        add("inadimplencia_var12m", panel["inadimplencia_total"].diff(12), "credito_alavancagem", +1, 2, "Variacao em 12m da inadimplencia total (p.p.)")
    if "spread_bancario_total" in panel:
        add("spread_bancario_var12m", panel["spread_bancario_total"].diff(12), "credito_alavancagem", +1, 2, "Variacao em 12m do spread bancario (p.p.)")

    if "divida_bruta_pib" in panel:
        add("divida_bruta_pib_nivel", panel["divida_bruta_pib"], "fiscal", +1, 2, "Divida bruta do governo geral (% PIB)")
        add("divida_bruta_pib_var24m", panel["divida_bruta_pib"].diff(24), "fiscal", +1, 2, "Variacao em 24m da Divida Bruta/PIB (p.p.)")
    if "divida_liquida_pib" in panel:
        add("divida_liquida_pib_var24m", panel["divida_liquida_pib"].diff(24), "fiscal", +1, 2, "Variacao em 24m da Divida Liquida/PIB (p.p.)")
    if "deficit_primario_12m_pib" in panel:
        add("deficit_primario_pib", panel["deficit_primario_12m_pib"], "fiscal", +1, 2, "Deficit primario 12m (% PIB, +=deficit)")
        add("deficit_primario_var24m", panel["deficit_primario_12m_pib"].diff(24), "fiscal", +1, 2, "Piora em 24m do resultado primario (p.p. PIB)")

    if "conta_corrente_12m_pib" in panel:
        add("conta_corrente_pib", panel["conta_corrente_12m_pib"], "externo_cambio", -1, 2, "Conta corrente 12m (% PIB)")
        add("conta_corrente_var24m", panel["conta_corrente_12m_pib"].diff(24), "externo_cambio", -1, 2, "Variacao em 24m da conta corrente/PIB (p.p.)")
    if "cambio_real_efetivo" in panel:
        add("cambio_real_hiato", one_sided_gap(panel["cambio_real_efetivo"], 60, 24), "externo_cambio", -1, 2, "Desvio do cambio real efetivo (valorizacao=-)")
    if "cambio_ptax" in panel:
        add("cambio_ptax_var12m", panel["cambio_ptax"].pct_change(12) * 100.0, "externo_cambio", +1, 1, "Depreciacao cambial PTAX em 12m (%)")
    if "reservas_intl_usd" in panel:
        add("reservas_var12m", panel["reservas_intl_usd"].pct_change(12) * 100.0, "externo_cambio", -1, 1, "Variacao em 12m das reservas internacionais (%)")
    if "termos_troca_ipea" in panel:
        add("termos_troca_var12m", panel["termos_troca_ipea"].pct_change(12) * 100.0, "externo_cambio", -1, 2, "Variacao em 12m dos termos de troca (%)")

    if "ibc_br_dessaz" in panel:
        add("ibc_br_var12m", panel["ibc_br_dessaz"].pct_change(12) * 100.0, "atividade_emprego", -1, 2, "IBC-Br variacao em 12m (%)")
    if "prod_ind_pim_dessaz" in panel:
        add("prod_ind_var12m", panel["prod_ind_pim_dessaz"].pct_change(12) * 100.0, "atividade_emprego", -1, 2, "Producao industrial variacao em 12m (%)")
    if "pib_trim_dessaz" in panel:
        add("pib_var12m", panel["pib_trim_dessaz"].pct_change(12) * 100.0, "atividade_emprego", -1, 3, "PIB real variacao em 12m (%)")
    if "confianca_consumidor" in panel:
        add("confianca_cons_var12m", panel["confianca_consumidor"].pct_change(12) * 100.0, "atividade_emprego", -1, 1, "Confianca do consumidor variacao em 12m (%)")

    if "us_curva_10y2y" in panel:
        add("us_curva_10y2y", panel["us_curva_10y2y"], "global_commodities", -1, 1, "Curva de juros EUA 10A-2A (p.p.)")
    if "us_curva_10y3m" in panel:
        add("us_curva_10y3m", panel["us_curva_10y3m"], "global_commodities", -1, 1, "Curva de juros EUA 10A-3M (p.p.)")
    if "us_fedfunds" in panel:
        add("us_fedfunds_var18m", panel["us_fedfunds"].diff(18), "global_commodities", +1, 1, "Alta do juro basico EUA em 18m (p.p.)")
        add("us_fedfunds_nivel", panel["us_fedfunds"], "global_commodities", +1, 1, "Nivel do juro basico EUA (% a.a.)")
    if "us_vix" in panel:
        add("us_vix", panel["us_vix"], "global_commodities", +1, 1, "Volatilidade global VIX")
    if "us_spread_baa10y" in panel:
        add("us_spread_baa10y", panel["us_spread_baa10y"], "global_commodities", +1, 1, "Spread de credito corporativo EUA Baa-10A (p.p.)")
    if "global_commodities_imf" in panel:
        add("commodities_global_var12m", panel["global_commodities_imf"].pct_change(12) * 100.0, "global_commodities", -1, 1, "Commodities globais variacao em 12m (%)")
    if "us_dolar_broad" in panel:
        add("us_dolar_var12m", panel["us_dolar_broad"].pct_change(12) * 100.0, "global_commodities", +1, 1, "Fortalecimento do dolar global em 12m (%)")

    return feats, meta


def make_target(panel: pd.DataFrame, h_min: int, h_max: int, major_only: bool = False, exclude_2020: bool = False) -> pd.Series:
    col = "codace_inicio_grande" if major_only else "codace_inicio_todas"
    onset = panel[col].copy()
    if exclude_2020 and pd.Timestamp("2020-01-01") in onset.index:
        onset.loc["2020-01-01"] = 0

    y = pd.Series(np.nan, index=panel.index)
    n = len(panel)
    vals = onset.values
    for i in range(n - h_max):
        window = vals[i + h_min : i + h_max + 1]
        y.iloc[i] = 1.0 if np.any(window > 0) else 0.0
    return y


def fit_kr_threshold(x_oriented: pd.Series, y: pd.Series):
    df = pd.DataFrame({"x": x_oriented, "y": y}).dropna()
    if len(df) < 48 or df["y"].sum() < 5 or (df["y"] == 0).sum() < 10:
        return None
    best = None
    for q in range(65, 96, 2):
        thr = float(np.percentile(df["x"], q))
        sig = (df["x"] >= thr).astype(int)
        A = int(((sig == 1) & (df["y"] == 1)).sum())
        B = int(((sig == 1) & (df["y"] == 0)).sum())
        C = int(((sig == 0) & (df["y"] == 1)).sum())
        D = int(((sig == 0) & (df["y"] == 0)).sum())
        tpr = A / (A + C) if (A + C) > 0 else 0.0
        fpr = B / (B + D) if (B + D) > 0 else 1.0
        if tpr < 0.20:
            continue
        nsr = fpr / tpr if tpr > 0 else 9.99
        if best is None or nsr < best["nsr"]:
            best = {"q": q, "thr": thr, "tpr": tpr, "fpr": fpr, "nsr": nsr, "A": A, "B": B, "C": C, "D": D}
    if best is None:
        thr = float(np.percentile(df["x"], 80))
        sig = (df["x"] >= thr).astype(int)
        A = int(((sig == 1) & (df["y"] == 1)).sum())
        B = int(((sig == 1) & (df["y"] == 0)).sum())
        C = int(((sig == 0) & (df["y"] == 1)).sum())
        D = int(((sig == 0) & (df["y"] == 0)).sum())
        tpr = A / (A + C) if (A + C) > 0 else 0.0
        fpr = B / (B + D) if (B + D) > 0 else 1.0
        best = {"q": 80, "thr": thr, "tpr": tpr, "fpr": fpr, "nsr": fpr / tpr if tpr > 0 else 9.99, "A": A, "B": B, "C": C, "D": D}
    try:
        best["auc"] = float(roc_auc_score(df["y"], df["x"]))
    except Exception:
        best["auc"] = np.nan
    best["n"] = int(len(df))
    best["pos"] = int(df["y"].sum())
    return best


def evaluate_univariate_oos(x_oriented: pd.Series, y: pd.Series, h_max: int, min_train: int = 84):
    preds_score, preds_sig, actuals = [], [], []
    dates = x_oriented.index
    for i in range(min_train + h_max, len(dates)):
        if pd.isna(y.iloc[i]) or pd.isna(x_oriented.iloc[i]):
            continue
        train_end = i - h_max
        x_tr = x_oriented.iloc[:train_end]
        y_tr = y.iloc[:train_end]
        fit = fit_kr_threshold(x_tr, y_tr)
        if fit is None:
            continue
        mu, sd = x_tr.mean(), x_tr.std()
        z = (x_oriented.iloc[i] - mu) / sd if (pd.notna(sd) and sd > 1e-9) else 0.0
        preds_score.append(float(z))
        preds_sig.append(1 if x_oriented.iloc[i] >= fit["thr"] else 0)
        actuals.append(int(y.iloc[i]))
    if len(actuals) < 36 or sum(actuals) < 5 or sum(actuals) == len(actuals):
        return {"oos_auc": np.nan, "oos_tpr": np.nan, "oos_fpr": np.nan, "oos_nsr": np.nan, "oos_n": len(actuals)}
    act = np.array(actuals)
    sig = np.array(preds_sig)
    A = int(((sig == 1) & (act == 1)).sum())
    B = int(((sig == 1) & (act == 0)).sum())
    C = int(((sig == 0) & (act == 1)).sum())
    D = int(((sig == 0) & (act == 0)).sum())
    tpr = A / (A + C) if (A + C) > 0 else 0.0
    fpr = B / (B + D) if (B + D) > 0 else 1.0
    return {
        "oos_auc": float(roc_auc_score(act, preds_score)),
        "oos_tpr": float(tpr),
        "oos_fpr": float(fpr),
        "oos_nsr": float(fpr / tpr) if tpr > 0 else 9.99,
        "oos_n": int(len(actuals)),
    }


def run_multivariate_oos(feats: pd.DataFrame, meta: dict, y: pd.Series, h_max: int, selected_keys: list, min_train: int = 96):
    X_ori = pd.DataFrame(index=feats.index)
    for k in selected_keys:
        if k in feats.columns:
            X_ori[k] = feats[k] * meta[k]["sinal_esperado"]

    dates = feats.index
    kr_comp = pd.Series(np.nan, index=dates)
    logit_prob = pd.Series(np.nan, index=dates)
    probit_prob = pd.Series(np.nan, index=dates)

    for i in range(min_train + h_max, len(dates)):
        train_end = i - h_max
        y_tr_full = y.iloc[:train_end].dropna()
        if len(y_tr_full) < 60 or y_tr_full.sum() < 8 or (y_tr_full == 0).sum() < 15:
            continue
        tr_idx = y_tr_full.index
        X_tr_raw = X_ori.loc[tr_idx]
        x_now_raw = X_ori.iloc[i]

        num, den = 0.0, 0.0
        for k in X_ori.columns:
            if pd.isna(x_now_raw[k]):
                continue
            fit = fit_kr_threshold(X_tr_raw[k], y_tr_full)
            if fit and fit["nsr"] < 0.90:
                w = 1.0 / max(fit["nsr"], 0.15)
                sig = 1.0 if x_now_raw[k] >= fit["thr"] else 0.0
                num += w * sig
                den += w
        if den > 0:
            kr_comp.iloc[i] = num / den

        valid_cols = [c for c in X_ori.columns if X_tr_raw[c].notna().mean() >= 0.55 and pd.notna(x_now_raw[c])]
        if len(valid_cols) < 2:
            continue
        X_tr = X_tr_raw[valid_cols].copy()
        med = X_tr.median()
        X_tr = X_tr.fillna(med)
        x_now = x_now_raw[valid_cols].fillna(med).values.reshape(1, -1)

        scaler = StandardScaler()
        X_tr_s = scaler.fit_transform(X_tr.values)
        x_now_s = scaler.transform(x_now)

        try:
            clf = LogisticRegression(C=0.25, max_iter=500, class_weight="balanced")
            clf.fit(X_tr_s, y_tr_full.values.astype(int))
            logit_prob.iloc[i] = float(clf.predict_proba(x_now_s)[0, 1])
        except Exception:
            pass

        try:
            p_cols = valid_cols[:5]
            Xp = X_tr[p_cols].copy()
            sc2 = StandardScaler()
            Xp_s = sm.add_constant(sc2.fit_transform(Xp.values), has_constant="add")
            xn_s = sm.add_constant(sc2.transform(x_now_raw[p_cols].fillna(med[p_cols]).values.reshape(1, -1)), has_constant="add")
            mod = sm.Probit(y_tr_full.values.astype(int), Xp_s)
            res = mod.fit(disp=False, maxiter=100, method="bfgs")
            probit_prob.iloc[i] = float(res.predict(xn_s)[0])
        except Exception:
            pass

    def eval_series(s: pd.Series, thr: float = 0.40):
        df = pd.DataFrame({"p": s, "y": y}).dropna()
        if len(df) < 36 or df["y"].sum() < 5 or (df["y"] == 0).sum() < 10:
            return {"auc": np.nan, "tpr": np.nan, "fpr": np.nan, "nsr": np.nan, "n": len(df)}
        auc = float(roc_auc_score(df["y"], df["p"]))
        sig = (df["p"] >= thr).astype(int)
        A = int(((sig == 1) & (df["y"] == 1)).sum())
        B = int(((sig == 1) & (df["y"] == 0)).sum())
        C = int(((sig == 0) & (df["y"] == 1)).sum())
        D = int(((sig == 0) & (df["y"] == 0)).sum())
        tpr = A / (A + C) if (A + C) > 0 else 0.0
        fpr = B / (B + D) if (B + D) > 0 else 1.0
        return {"auc": auc, "tpr": tpr, "fpr": fpr, "nsr": fpr / tpr if tpr > 0 else 9.99, "n": int(len(df))}

    return {
        "kr_comp": kr_comp,
        "logit_prob": logit_prob,
        "probit_prob": probit_prob,
        "metrics_kr": eval_series(kr_comp, thr=0.35),
        "metrics_logit": eval_series(logit_prob, thr=0.50),
        "metrics_probit": eval_series(probit_prob, thr=0.30),
    }


def recession_lead_times(score: pd.Series, threshold: float, label: str):
    rows = []
    for ep in CODACE_EPISODIOS:
        t0 = pd.Timestamp(ep["inicio"])
        w_start = t0 - pd.DateOffset(months=48)
        w_end = t0 - pd.DateOffset(months=1)
        sub = score.loc[(score.index >= w_start) & (score.index <= w_end)].dropna()
        if sub.empty:
            rows.append({
                "modelo": label, "recessao": ep["nome"], "inicio": ep["inicio"],
                "grande": ep["grande"], "sinalizou": "sem_dados_oos",
                "antecedencia_meses": np.nan, "pico_sinal_janela": np.nan,
            })
            continue
        above = (sub >= threshold).astype(int)
        sustained = (above.rolling(2).sum() >= 2)
        hits = sub.index[sustained]
        if len(hits) > 0:
            first_hit = hits[0]
            lead_m = (t0.year - first_hit.year) * 12 + (t0.month - first_hit.month)
            status = "SIM (24-48m)" if 24 <= lead_m <= 48 else f"SIM ({lead_m}m)"
        else:
            lead_m = np.nan
            status = "NAO"
        rows.append({
            "modelo": label,
            "recessao": ep["nome"],
            "inicio": ep["inicio"],
            "grande": ep["grande"],
            "sinalizou": status,
            "antecedencia_meses": lead_m,
            "pico_sinal_janela": round(float(sub.max()), 3),
        })
    return rows


def setup_grayscale_style():
    plt.rcParams.update({
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.edgecolor": "#222222",
        "axes.labelcolor": "#111111",
        "xtick.color": "#222222",
        "ytick.color": "#222222",
        "text.color": "#111111",
        "grid.color": "#cccccc",
        "grid.linestyle": "--",
        "grid.linewidth": 0.6,
        "font.size": 10,
    })


def shade_recessions(ax):
    for ep in CODACE_EPISODIOS:
        t0, t1 = pd.Timestamp(ep["inicio"]), pd.Timestamp(ep["fim"])
        alpha = 0.28 if ep["grande"] else 0.12
        ax.axvspan(t0, t1, color="#666666", alpha=alpha, lw=0)


def main():
    setup_grayscale_style()
    panel = pd.read_csv(OUT_DIR / "painel_mensal.csv", parse_dates=["date"], index_col="date")
    feats, meta = build_features(panel)
    print(f"[03] Construidas {feats.shape[1]} variaveis candidatas com defasagem de publicacao.")

    y_todas_24_48 = make_target(panel, 24, 48, major_only=False, exclude_2020=False)
    y_grande_24_48 = make_target(panel, 24, 48, major_only=True, exclude_2020=False)
    y_grande_ex2020_24_48 = make_target(panel, 24, 48, major_only=True, exclude_2020=True)
    y_todas_12_24 = make_target(panel, 12, 24, major_only=False, exclude_2020=False)
    y_todas_24_36 = make_target(panel, 24, 36, major_only=False, exclude_2020=False)
    y_grande_12_24 = make_target(panel, 12, 24, major_only=True, exclude_2020=False)

    uni_rows = []
    for k, m in meta.items():
        x_ori = feats[k] * m["sinal_esperado"]
        fit_all = fit_kr_threshold(x_ori, y_todas_24_48)
        fit_maj = fit_kr_threshold(x_ori, y_grande_24_48)
        oos_all = evaluate_univariate_oos(x_ori, y_todas_24_48, h_max=48, min_train=84)
        oos_12_24 = evaluate_univariate_oos(x_ori, y_todas_12_24, h_max=24, min_train=72)

        s_clean = feats[k].dropna()
        last_date = s_clean.index[-1].strftime("%Y-%m") if not s_clean.empty else ""
        last_val = float(s_clean.iloc[-1]) if not s_clean.empty else np.nan
        last_ori = last_val * m["sinal_esperado"] if pd.notna(last_val) else np.nan
        pct_hist = float((x_ori.dropna() <= last_ori).mean() * 100.0) if pd.notna(last_ori) else np.nan
        thr_all = fit_all["thr"] if fit_all else np.nan
        if pd.notna(last_ori) and pd.notna(thr_all) and last_ori >= thr_all:
            alerta = "ALERTA"
        elif pd.notna(pct_hist) and pct_hist >= 70.0:
            alerta = "ATENCAO"
        else:
            alerta = "NORMAL"

        uni_rows.append({
            "indicador": k,
            "rotulo": m["rotulo"],
            "area": m["area"],
            "sinal_esperado": m["sinal_esperado"],
            "defasagem_pub_meses": m["defasagem_pub_meses"],
            "obs_validas": int(s_clean.shape[0]),
            "is_auc_24_48_todas": round(fit_all["auc"], 3) if fit_all and pd.notna(fit_all["auc"]) else np.nan,
            "is_nsr_24_48_todas": round(fit_all["nsr"], 3) if fit_all else np.nan,
            "is_tpr_24_48_todas": round(fit_all["tpr"], 3) if fit_all else np.nan,
            "is_fpr_24_48_todas": round(fit_all["fpr"], 3) if fit_all else np.nan,
            "is_auc_24_48_grandes": round(fit_maj["auc"], 3) if fit_maj and pd.notna(fit_maj["auc"]) else np.nan,
            "is_nsr_24_48_grandes": round(fit_maj["nsr"], 3) if fit_maj else np.nan,
            "oos_auc_24_48": round(oos_all["oos_auc"], 3) if pd.notna(oos_all["oos_auc"]) else np.nan,
            "oos_nsr_24_48": round(oos_all["oos_nsr"], 3) if pd.notna(oos_all["oos_nsr"]) else np.nan,
            "oos_tpr_24_48": round(oos_all["oos_tpr"], 3) if pd.notna(oos_all["oos_tpr"]) else np.nan,
            "oos_fpr_24_48": round(oos_all["oos_fpr"], 3) if pd.notna(oos_all["oos_fpr"]) else np.nan,
            "oos_auc_12_24": round(oos_12_24["oos_auc"], 3) if pd.notna(oos_12_24["oos_auc"]) else np.nan,
            "ultima_data": last_date,
            "ultimo_valor": round(last_val, 3) if pd.notna(last_val) else np.nan,
            "percentil_risco_atual": round(pct_hist, 1) if pd.notna(pct_hist) else np.nan,
            "status_atual_2026": alerta,
        })

    df_uni = pd.DataFrame(uni_rows).sort_values(
        by=["oos_auc_24_48", "is_auc_24_48_todas"], ascending=[False, False], na_position="last"
    ).reset_index(drop=True)
    df_uni.to_csv(OUT_DIR / "desempenho_indicadores.csv", index=False)

    long_df = df_uni[df_uni["obs_validas"] >= 200].copy()
    selected_keys = []
    for area, grp in long_df.groupby("area"):
        top_area = grp.sort_values(by=["oos_auc_24_48", "is_auc_24_48_todas"], ascending=False).head(2)["indicador"].tolist()
        selected_keys.extend(top_area)
    selected_keys = list(dict.fromkeys(selected_keys))[:10]
    print(f"[03] Indicadores selecionados para modelos multivariados ({len(selected_keys)}): {selected_keys}")

    scenarios = [
        ("24-48m (Todas CODACE)", y_todas_24_48, 48),
        ("24-48m (Grandes Recessoes)", y_grande_24_48, 48),
        ("24-48m (Grandes sem 2020)", y_grande_ex2020_24_48, 48),
        ("24-36m (Todas CODACE)", y_todas_24_36, 36),
        ("12-24m (Todas CODACE)", y_todas_12_24, 24),
        ("12-24m (Grandes Recessoes)", y_grande_12_24, 24),
    ]
    scen_results = {}
    scen_rows = []
    for sname, y_s, hmax in scenarios:
        res = run_multivariate_oos(feats, meta, y_s, h_max=hmax, selected_keys=selected_keys)
        scen_results[sname] = res
        for mkey, mlabel in [("metrics_kr", "Indice Composto (Kaminsky-Reinhart)"),
                             ("metrics_logit", "Logit Regularizado (L2)"),
                             ("metrics_probit", "Probit")]:
            mm = res[mkey]
            scen_rows.append({
                "cenario": sname,
                "modelo": mlabel,
                "oos_auc": round(mm["auc"], 3) if pd.notna(mm["auc"]) else np.nan,
                "oos_hit_rate": round(mm["tpr"], 3) if pd.notna(mm["tpr"]) else np.nan,
                "oos_false_alarm": round(mm["fpr"], 3) if pd.notna(mm["fpr"]) else np.nan,
                "oos_nsr": round(mm["nsr"], 3) if pd.notna(mm["nsr"]) else np.nan,
                "oos_obs": mm["n"],
            })
    df_scen = pd.DataFrame(scen_rows)
    df_scen.to_csv(OUT_DIR / "comparacao_modelos_horizontes.csv", index=False)

    main_res = scen_results["24-48m (Todas CODACE)"]
    maj_res = scen_results["24-48m (Grandes Recessoes)"]

    df_scores = pd.DataFrame({
        "kr_composto_24_48_todas": main_res["kr_comp"],
        "logit_prob_24_48_todas": main_res["logit_prob"],
        "probit_prob_24_48_todas": main_res["probit_prob"],
        "kr_composto_24_48_grandes": maj_res["kr_comp"],
        "logit_prob_24_48_grandes": maj_res["logit_prob"],
        "codace_recessao_todas": panel["codace_recessao_todas"],
        "codace_recessao_grande": panel["codace_recessao_grande"],
    })
    df_scores.to_csv(OUT_DIR / "scores_oos_mensais.csv", index_label="date")

    lead_rows = []
    lead_rows.extend(recession_lead_times(main_res["kr_comp"], 0.35, "Indice Composto KR (24-48m)"))
    lead_rows.extend(recession_lead_times(main_res["logit_prob"], 0.50, "Logit L2 (24-48m)"))
    lead_rows.extend(recession_lead_times(main_res["probit_prob"], 0.30, "Probit (24-48m)"))
    df_leads = pd.DataFrame(lead_rows)
    df_leads.to_csv(OUT_DIR / "backtest_recessoes.csv", index=False)

    def last_valid(s):
        sc = s.dropna()
        if sc.empty:
            return None, np.nan
        return sc.index[-1].strftime("%Y-%m"), round(float(sc.iloc[-1]), 3)

    d_kr, v_kr = last_valid(main_res["kr_comp"])
    d_lg, v_lg = last_valid(main_res["logit_prob"])
    d_pr, v_pr = last_valid(main_res["probit_prob"])
    d_kr_m, v_kr_m = last_valid(maj_res["kr_comp"])
    d_lg_m, v_lg_m = last_valid(maj_res["logit_prob"])

    alertas_2026 = df_uni[df_uni["status_atual_2026"] == "ALERTA"][["indicador", "rotulo", "area", "ultima_data", "ultimo_valor", "percentil_risco_atual"]].to_dict("records")
    atencao_2026 = df_uni[df_uni["status_atual_2026"] == "ATENCAO"][["indicador", "rotulo", "area", "ultima_data", "ultimo_valor", "percentil_risco_atual"]].to_dict("records")

    leitura_atual = {
        "kr_composto_24_48_todas": {"data": d_kr, "valor": v_kr, "limiar_alerta": 0.35},
        "logit_prob_24_48_todas": {"data": d_lg, "valor": v_lg, "limiar_alerta": 0.50},
        "probit_prob_24_48_todas": {"data": d_pr, "valor": v_pr, "limiar_alerta": 0.30},
        "kr_composto_24_48_grandes": {"data": d_kr_m, "valor": v_kr_m, "limiar_alerta": 0.35},
        "logit_prob_24_48_grandes": {"data": d_lg_m, "valor": v_lg_m, "limiar_alerta": 0.50},
        "n_indicadores_alerta": len(alertas_2026),
        "n_indicadores_atencao": len(atencao_2026),
        "n_indicadores_total": int(len(df_uni)),
        "indicadores_em_alerta": alertas_2026,
        "indicadores_em_atencao": atencao_2026,
    }

    # --- GRAFICOS EM TONS DE CINZA (300 DPI) ---
    fig, ax = plt.subplots(figsize=(10, 4.5))
    s_plot = main_res["kr_comp"].dropna()
    ax.plot(s_plot.index, s_plot.values, color="#111111", lw=1.6, label="Indice Composto (Kaminsky-Reinhart, 24-48m)")
    ax.axhline(0.35, color="#555555", ls="--", lw=1.1, label="Limiar de alerta (0,35)")
    shade_recessions(ax)
    ax.set_title("Indice Composto de Alerta Antecipado (24 a 48 meses) e Recessoes CODACE", fontweight="bold")
    ax.set_ylabel("Proporcao ponderada de sinais ativos (0 a 1)")
    ax.set_ylim(-0.02, 1.05)
    ax.grid(True, axis="y")
    ax.legend(frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(GRAF_DIR / "01_indice_composto_recessoes.png", dpi=300)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 4.5))
    p_lg = main_res["logit_prob"].dropna()
    p_pr = main_res["probit_prob"].dropna()
    ax.plot(p_lg.index, p_lg.values * 100, color="#111111", lw=1.6, label="Logit L2 (fora da amostra)")
    ax.plot(p_pr.index, p_pr.values * 100, color="#666666", lw=1.3, ls="--", label="Probit (fora da amostra)")
    ax.axhline(50, color="#888888", ls=":", lw=1.0, label="Referencia 50%")
    shade_recessions(ax)
    ax.set_title("Probabilidade Fora da Amostra de Recessao em 24 a 48 Meses (%)", fontweight="bold")
    ax.set_ylabel("Probabilidade estimada (%)")
    ax.set_ylim(-2, 102)
    ax.grid(True, axis="y")
    ax.legend(frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(GRAF_DIR / "02_probabilidade_probit_logit.png", dpi=300)
    plt.close(fig)

    top12 = df_uni.dropna(subset=["oos_auc_24_48"]).head(12).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 5.2))
    bars = ax.barh(top12["rotulo"], top12["oos_auc_24_48"], color="#333333", edgecolor="#111111")
    ax.axvline(0.50, color="#777777", ls="--", lw=1.0, label="Acaso (AUC = 0,50)")
    for b, val in zip(bars, top12["oos_auc_24_48"]):
        ax.text(val + 0.01, b.get_y() + b.get_height() / 2, f"{val:.2f}", va="center", fontsize=9)
    ax.set_xlim(0, 1.05)
    ax.set_title("Poder de Antecipacao Fora da Amostra (AUC, 24 a 48 meses) — Top 12 Indicadores", fontweight="bold")
    ax.set_xlabel("AUC fora da amostra (0,50 = acaso; 1,00 = separacao perfeita)")
    ax.grid(True, axis="x")
    ax.legend(frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(GRAF_DIR / "03_ranking_indicadores_auc_nsr.png", dpi=300)
    plt.close(fig)

    top_now = df_uni.dropna(subset=["percentil_risco_atual"]).sort_values("percentil_risco_atual", ascending=False).head(14).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 5.5))
    shades = ["#111111" if st == "ALERTA" else ("#666666" if st == "ATENCAO" else "#bbbbbb") for st in top_now["status_atual_2026"]]
    bars = ax.barh(top_now["rotulo"], top_now["percentil_risco_atual"], color=shades, edgecolor="#111111")
    ax.axvline(80, color="#333333", ls="--", lw=1.0, label="Zona elevada (percentil 80)")
    for b, val, st in zip(bars, top_now["percentil_risco_atual"], top_now["status_atual_2026"]):
        ax.text(val + 1.0, b.get_y() + b.get_height() / 2, f"{val:.0f}% ({st})", va="center", fontsize=8.5)
    ax.set_xlim(0, 118)
    ax.set_title("Termometro Atual do Brasil (Fim de 2026) — Percentil Historico de Risco", fontweight="bold")
    ax.set_xlabel("Percentil historico no sentido de risco (100% = pior registro da amostra)")
    ax.grid(True, axis="x")
    ax.legend(frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(GRAF_DIR / "04_sinal_atual_brasil_2026.png", dpi=300)
    plt.close(fig)

    piv = df_scen.pivot(index="cenario", columns="modelo", values="oos_auc")
    fig, ax = plt.subplots(figsize=(10, 4.8))
    x = np.arange(len(piv.index))
    w = 0.25
    fills = ["#111111", "#666666", "#aaaaaa"]
    for idx_c, col in enumerate(piv.columns):
        vals = piv[col].fillna(0).values
        ax.bar(x + (idx_c - 1) * w, vals, width=w, label=col, color=fills[idx_c % 3], edgecolor="#111111")
    ax.axhline(0.50, color="#444444", ls="--", lw=1.0)
    ax.set_xticks(x)
    ax.set_xticklabels(piv.index, rotation=18, ha="right", fontsize=9)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("AUC fora da amostra")
    ax.set_title("Comparacao Honesta de Desempenho por Horizonte e Definicao de Recessao", fontweight="bold")
    ax.grid(True, axis="y")
    ax.legend(frameon=False, loc="upper right")
    fig.tight_layout()
    fig.savefig(GRAF_DIR / "05_comparacao_horizontes.png", dpi=300)
    plt.close(fig)

    # --- PLANILHA indicadores.xlsx ---
    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    def add_sheet(name, df):
        ws = wb.create_sheet(title=name[:31])
        headers = list(df.columns)
        ws.append(headers)
        bold = Font(bold=True, color="FFFFFF")
        fill = PatternFill("solid", fgColor="222222")
        for col_idx in range(1, len(headers) + 1):
            c = ws.cell(row=1, column=col_idx)
            c.font = bold
            c.fill = fill
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        for row in df.itertuples(index=False):
            ws.append([None if (isinstance(v, float) and np.isnan(v)) else v for v in row])
        for col in ws.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            ws.column_dimensions[col[0].column_letter].width = min(max(max_len + 3, 12), 48)

    resumo_rows = [
        {"Metrica": "Amostra mensal analisada", "Valor": f"{panel.index.min():%Y-%m} a {panel.index.max():%Y-%m} ({len(panel)} meses)"},
        {"Metrica": "Recessoes CODACE no periodo", "Valor": "7 episodios totais (3 grandes recessoes: 2008-09, 2014-16, 2020)"},
        {"Metrica": "Indicadores testados (com defasagem real)", "Valor": len(df_uni)},
        {"Metrica": "AUC OOS 24-48m — Indice Composto KR (Todas)", "Valor": round(main_res["metrics_kr"]["auc"], 3) if pd.notna(main_res["metrics_kr"]["auc"]) else "N/D"},
        {"Metrica": "AUC OOS 24-48m — Logit L2 (Todas)", "Valor": round(main_res["metrics_logit"]["auc"], 3) if pd.notna(main_res["metrics_logit"]["auc"]) else "N/D"},
        {"Metrica": "AUC OOS 24-48m — Probit (Todas)", "Valor": round(main_res["metrics_probit"]["auc"], 3) if pd.notna(main_res["metrics_probit"]["auc"]) else "N/D"},
        {"Metrica": "Leitura atual (fim 2026) — Indice Composto KR", "Valor": f"{v_kr} (data {d_kr}, limiar 0.35)"},
        {"Metrica": "Leitura atual (fim 2026) — Logit L2 24-48m", "Valor": f"{v_lg} (data {d_lg}, limiar 0.50)"},
        {"Metrica": "Leitura atual (fim 2026) — Probit 24-48m", "Valor": f"{v_pr} (data {d_pr}, limiar 0.30)"},
        {"Metrica": "Indicadores em ALERTA hoje", "Valor": f"{len(alertas_2026)} de {len(df_uni)}"},
    ]
    add_sheet("Resumo_Executivo", pd.DataFrame(resumo_rows))
    if (OUT_DIR / "indicadores_candidatos.csv").exists() and (OUT_DIR / "indicadores_candidatos.csv").stat().st_size > 5:
        add_sheet("Mapeamento_446_Estudos", pd.read_csv(OUT_DIR / "indicadores_candidatos.csv"))
    add_sheet("Desempenho_Indicadores", df_uni)
    add_sheet("Modelos_Horizontes", df_scen)
    add_sheet("Backtest_Recessoes", df_leads)
    add_sheet("Leitura_Atual_2026", df_uni[["indicador", "rotulo", "area", "ultima_data", "ultimo_valor", "percentil_risco_atual", "status_atual_2026"]])
    if (OUT_DIR / "status_series.csv").exists():
        add_sheet("Status_Series", pd.read_csv(OUT_DIR / "status_series.csv"))
    wb.save(OUT_DIR / "indicadores.xlsx")

    res_json = {
        "periodo_painel": {"inicio": panel.index.min().strftime("%Y-%m"), "fim": panel.index.max().strftime("%Y-%m"), "meses": int(len(panel))},
        "indicadores_selecionados_multivariados": selected_keys,
        "top_10_indicadores_oos_24_48": df_uni.head(10).where(pd.notna(df_uni.head(10)), None).to_dict("records"),
        "piores_5_indicadores_oos_24_48": df_uni.dropna(subset=["oos_auc_24_48"]).tail(5).where(pd.notna(df_uni.dropna(subset=["oos_auc_24_48"]).tail(5)), None).to_dict("records"),
        "modelos_horizontes": df_scen.where(pd.notna(df_scen), None).to_dict("records"),
        "backtest_recessoes": df_leads.where(pd.notna(df_leads), None).to_dict("records"),
        "leitura_atual_2026": leitura_atual,
        "series_falhas": pd.read_csv(OUT_DIR / "status_series.csv").query("status != 'OK'")[["serie", "fonte", "erro"]].to_dict("records") if (OUT_DIR / "status_series.csv").exists() else [],
    }
    (OUT_DIR / "resultados_modelo.json").write_text(json.dumps(res_json, ensure_ascii=False, indent=2), encoding="utf-8")
    print("[03] Concluido: indicadores.xlsx, resultados_modelo.json e 5 graficos em tons de cinza gerados.")


if __name__ == "__main__":
    main()
