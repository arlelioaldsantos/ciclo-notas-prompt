#!/usr/bin/env python3
"""Etapa 3 (v2): modelo de indicadores antecedentes apenas para recessoes CODACE de origem domestica.

ALVO v2: recessoes que comecaram na economia brasileira e por causa dela:
  - 2001 (crise de energia / apagao), inicio 2001-04
  - 2003 (aperto depois da crise de confianca de 2002), inicio 2003-01
  - 2014-2016 (grande recessao brasileira), inicio 2014-04
EXCLUIDAS por origem externa: 1995 (Mexico), 1998-1999 (Asia/Russia/crise cambial),
  2008-2009 (crise financeira global) e 2020 (pandemia).

MASCARA (ligavel/desligavel por MASCARAR_EXTERNAS ou pela variavel de ambiente MASCARA_EXTERNAS=0):
  para cada episodio externo, os 48 meses anteriores ao seu inicio MAIS os meses do proprio episodio
  sao retirados TANTO dos positivos quanto dos negativos. Assim, um sinal que antecedeu uma crise
  vinda de fora nao conta como alarme falso, e um mes que por acaso antecede uma recessao domestica
  mas esta dentro da janela de uma crise externa tambem sai da conta.
  Observacao importante: a janela de 24-48 meses antes de 2001 cai quase toda dentro da mascara de
  1998-1999, entao 2001 praticamente nao entra na avaliacao de 24-48 meses (entra em 12-24 meses).

Validacao: leave-one-episode-out (LOEO, principal, dado o numero minimo de episodios) e janela
expansiva fora da amostra (quando ha positivos suficientes). Limites de amostra pequena sao reportados.
"""
import importlib.util
import json
import os
import shutil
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
V1_DIR = OUT_DIR / "v1_todas_recessoes"
GRAF_DIR = OUT_DIR / "graficos"

spec = importlib.util.spec_from_file_location("v1mod", ROOT / "modelo" / "03_estimar_backtest.py")
v1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v1)

# ---------------- interruptores ----------------
MASCARAR_EXTERNAS = os.environ.get("MASCARA_EXTERNAS", "1") != "0"
MESES_ANTES_EXTERNA = 48

DOMESTICAS = [
    {"nome": "2001", "inicio": "2001-04-01", "fim": "2001-12-01", "motivo": "crise de energia (apagao)"},
    {"nome": "2003", "inicio": "2003-01-01", "fim": "2003-06-01", "motivo": "aperto apos a crise de confianca de 2002"},
    {"nome": "2014-2016", "inicio": "2014-04-01", "fim": "2016-12-01", "motivo": "grande recessao brasileira"},
]
EXTERNAS = [
    {"nome": "1995", "inicio": "1995-04-01", "fim": "1995-09-01", "motivo": "crise do Mexico"},
    {"nome": "1998-1999", "inicio": "1998-01-01", "fim": "1999-03-01", "motivo": "crises da Asia e da Russia, crise cambial"},
    {"nome": "2008-2009", "inicio": "2008-10-01", "fim": "2009-03-01", "motivo": "crise financeira global"},
    {"nome": "2020", "inicio": "2020-01-01", "fim": "2020-06-01", "motivo": "pandemia"},
]
# Conjunto fixo definido antes de olhar resultados (sem escolher pelo desempenho fora da amostra).
# Apenas series com cobertura desde o fim dos anos 1990, para que 2001 e 2003 possam ser avaliadas.
FIXOS = ["credito_pib_var24m", "credito_pib_hiato", "selic_real_expost", "selic_var18m",
         "conta_corrente_pib", "cambio_real_hiato", "termos_troca_var12m", "reservas_var12m",
         "us_fedfunds_var18m", "us_curva_10y3m", "cambio_ptax_var12m"]
LIMIARES = {"kr": 0.35, "logit": 0.50, "probit": 0.30}
HORIZONTES = {"24-48m": (24, 48), "24-36m": (24, 36), "12-24m": (12, 24)}


def guardar_v1():
    if V1_DIR.exists():
        return
    V1_DIR.mkdir(parents=True)
    for p in OUT_DIR.iterdir():
        if p.name == V1_DIR.name:
            continue
        if p.is_dir():
            shutil.copytree(p, V1_DIR / p.name)
        else:
            shutil.copy2(p, V1_DIR / p.name)


def mascara_externas(index):
    m = pd.Series(False, index=index)
    if not MASCARAR_EXTERNAS:
        return m
    for ep in EXTERNAS:
        t0, t1 = pd.Timestamp(ep["inicio"]), pd.Timestamp(ep["fim"])
        m |= (index >= t0 - pd.DateOffset(months=MESES_ANTES_EXTERNA)) & (index <= t1)
    return m


def alvo(index, hmin, hmax, mask):
    onset = pd.Series(0, index=index)
    for ep in DOMESTICAS:
        onset.loc[pd.Timestamp(ep["inicio"])] = 1
    y = pd.Series(np.nan, index=index)
    vals = onset.values
    n = len(index)
    for i in range(n - hmax):
        y.iloc[i] = 1.0 if np.any(vals[i + hmin: i + hmax + 1] > 0) else 0.0
    y[mask.values] = np.nan
    return y


def auc_seguro(y, s):
    y = np.asarray(y); s = np.asarray(s)
    if len(y) == 0 or y.sum() == 0 or y.sum() == len(y):
        return np.nan
    return float(roc_auc_score(y, s))


def taxas(y, sig):
    y = np.asarray(y); sig = np.asarray(sig)
    pos, neg = y == 1, y == 0
    tpr = float(sig[pos].mean()) if pos.sum() else np.nan
    fpr = float(sig[neg].mean()) if neg.sum() else np.nan
    nsr = fpr / tpr if (tpr and tpr > 0 and pd.notna(fpr)) else np.nan
    return tpr, fpr, nsr


def ajustar(Xtr, ytr, xnow):
    """Ajusta KR composto, Logit L2 e Probit no treino e devolve scores para as linhas de xnow."""
    out = {"kr": np.full(len(xnow), np.nan), "logit": np.full(len(xnow), np.nan), "probit": np.full(len(xnow), np.nan)}
    if len(ytr) < 36 or ytr.sum() < 4 or (ytr == 0).sum() < 10:
        return out
    num = np.zeros(len(xnow)); den = 0.0
    for k in Xtr.columns:
        fit = v1.fit_kr_threshold(Xtr[k], ytr)
        if fit and fit["nsr"] < 0.90:
            w = 1.0 / max(fit["nsr"], 0.15)
            xn = xnow[k].values
            sig = np.where(np.isnan(xn), np.nan, (xn >= fit["thr"]).astype(float))
            ok = ~np.isnan(sig)
            num[ok] += w * sig[ok]
            den += w
    if den > 0:
        out["kr"] = num / den
    cols = [c for c in Xtr.columns if Xtr[c].notna().mean() >= 0.55]
    if len(cols) >= 2:
        A = Xtr[cols]; med = A.median()
        A = A.fillna(med); B = xnow[cols].fillna(med)
        sc = StandardScaler(); As = sc.fit_transform(A.values); Bs = sc.transform(B.values)
        try:
            clf = LogisticRegression(C=0.25, max_iter=500, class_weight="balanced")
            clf.fit(As, ytr.values.astype(int))
            out["logit"] = clf.predict_proba(Bs)[:, 1]
        except Exception:
            pass
        try:
            pc = cols[:5]
            sc2 = StandardScaler()
            Ap = sm.add_constant(sc2.fit_transform(A[pc].values), has_constant="add")
            Bp = sm.add_constant(sc2.transform(B[pc].values), has_constant="add")
            res = sm.Probit(ytr.values.astype(int), Ap).fit(disp=False, maxiter=100, method="bfgs")
            out["probit"] = np.asarray(res.predict(Bp), dtype=float)
        except Exception:
            pass
    return out


def orientado(feats, meta, keys):
    X = pd.DataFrame(index=feats.index)
    for k in keys:
        if k in feats.columns:
            X[k] = feats[k] * meta[k]["sinal_esperado"]
    return X


def loeo(X, y, hmin, hmax):
    """Leave-one-episode-out: para cada recessao domestica, retira do treino os 48 meses antes dela
    ate o fim dela; preve esses meses com o modelo treinado sem eles."""
    idx = X.index
    preds = {m: pd.Series(np.nan, index=idx) for m in LIMIARES}
    acum = {m: pd.Series(0.0, index=idx) for m in LIMIARES}
    cont = {m: pd.Series(0, index=idx) for m in LIMIARES}
    fora_blocos = np.ones(len(idx), dtype=bool)
    for ep in DOMESTICAS:
        t0, t1 = pd.Timestamp(ep["inicio"]), pd.Timestamp(ep["fim"])
        fora_blocos &= ~((idx >= t0 - pd.DateOffset(months=48)) & (idx <= t1))
    folds = []
    for ep in DOMESTICAS:
        t0, t1 = pd.Timestamp(ep["inicio"]), pd.Timestamp(ep["fim"])
        bloco = (idx >= t0 - pd.DateOffset(months=48)) & (idx <= t1)
        tr = (~bloco) & y.notna().values
        te = bloco & y.notna().values
        ytr = y[tr]
        info = {"episodio": ep["nome"], "meses_teste": int(te.sum()), "positivos_teste": int(y[te].sum()) if te.sum() else 0,
                "positivos_treino": int(ytr.sum())}
        if te.sum() == 0:
            folds.append(info); continue
        res = ajustar(X[tr], ytr, X[te])
        for m in LIMIARES:
            preds[m].loc[idx[te]] = res[m]
        # negativos fora de qualquer janela domestica: previstos em cada dobra e depois promediados
        fora = fora_blocos & y.notna().values & (y.values == 0)
        if fora.sum():
            rf = ajustar(X[tr], ytr, X[fora])
            for m in LIMIARES:
                acum[m].loc[idx[fora]] += np.nan_to_num(rf[m], nan=0.0)
                cont[m].loc[idx[fora]] += (~np.isnan(rf[m])).astype(int)
        folds.append(info)
    for m in LIMIARES:
        sel = (cont[m] > 0) & preds[m].isna()
        preds[m][sel] = acum[m][sel] / cont[m][sel]
    return preds, folds


def expanding(X, y, hmax, min_train=72):
    idx = X.index
    preds = {m: pd.Series(np.nan, index=idx) for m in LIMIARES}
    for i in range(len(idx)):
        train_end = i - hmax  # o alvo de s so e conhecido em s + hmax
        if train_end < min_train:
            continue
        tr_mask = np.zeros(len(idx), dtype=bool); tr_mask[:train_end] = True
        tr = tr_mask & y.notna().values
        res = ajustar(X[tr], y[tr], X.iloc[[i]])
        for m in LIMIARES:
            preds[m].iloc[i] = res[m][0]
    return preds


def avaliar(pred, y, thr):
    df = pd.DataFrame({"p": pred, "y": y}).dropna()
    if len(df) < 12:
        return {"auc": np.nan, "tpr": np.nan, "fpr": np.nan, "nsr": np.nan, "n": len(df), "pos": int(df["y"].sum()) if len(df) else 0}
    tpr, fpr, nsr = taxas(df["y"], (df["p"] >= thr).astype(int))
    return {"auc": auc_seguro(df["y"], df["p"]), "tpr": tpr, "fpr": fpr, "nsr": nsr, "n": int(len(df)), "pos": int(df["y"].sum())}


def antecedencia(score, thr, nome_modelo):
    rows = []
    for ep in DOMESTICAS:
        t0 = pd.Timestamp(ep["inicio"])
        sub_all = score.loc[(score.index >= t0 - pd.DateOffset(months=48)) & (score.index <= t0 - pd.DateOffset(months=1))]
        sub = sub_all.dropna()
        base = {"modelo": nome_modelo, "recessao": ep["nome"], "inicio": ep["inicio"][:7],
                "meses_com_previsao_na_janela": int(len(sub)), "meses_na_janela": int(len(sub_all))}
        if len(sub) < 6:
            rows.append({**base, "sinalizou": "sem avaliacao (janela mascarada ou sem previsao)",
                         "antecedencia_meses": np.nan, "pico": round(float(sub.max()), 3) if len(sub) else np.nan})
            continue
        above = (sub >= thr).astype(int)
        hits = sub.index[(above.rolling(2).sum() >= 2)]
        if len(hits):
            lead = (t0.year - hits[0].year) * 12 + (t0.month - hits[0].month)
            st = "SIM (24-48m)" if 24 <= lead <= 48 else f"SIM ({lead}m)"
        else:
            lead, st = np.nan, "NAO"
        rows.append({**base, "sinalizou": st, "antecedencia_meses": lead, "pico": round(float(sub.max()), 3)})
    return rows


def r3(x):
    return round(float(x), 3) if x is not None and pd.notna(x) else None


def shade(ax):
    for ep in DOMESTICAS:
        ax.axvspan(pd.Timestamp(ep["inicio"]), pd.Timestamp(ep["fim"]), color="#444444", alpha=0.35, lw=0)
    for ep in EXTERNAS:
        ax.axvspan(pd.Timestamp(ep["inicio"]), pd.Timestamp(ep["fim"]), facecolor="none", edgecolor="#777777", hatch="////", lw=0.5)


def main():
    guardar_v1()
    GRAF_DIR.mkdir(parents=True, exist_ok=True)
    v1.setup_grayscale_style()
    panel = pd.read_csv(V1_DIR / "painel_mensal.csv", parse_dates=["date"], index_col="date")
    feats, meta = build = v1.build_features(panel)
    idx = feats.index
    mask = mascara_externas(idx)
    fixos = [k for k in FIXOS if k in feats.columns]
    X = orientado(feats, meta, fixos)
    print(f"[03v2] mascara_externas={MASCARAR_EXTERNAS}; meses mascarados={int(mask.sum())}; indicadores fixos={fixos}")

    alvos = {h: alvo(idx, a, b, mask) for h, (a, b) in HORIZONTES.items()}
    contagem = {h: {"meses_avaliaveis": int(y.notna().sum()), "meses_positivos": int((y == 1).sum())} for h, y in alvos.items()}
    print("[03v2] contagem de alvos:", contagem)

    # tabela da mascara
    mask_rows = []
    for ep in EXTERNAS:
        t0, t1 = pd.Timestamp(ep["inicio"]), pd.Timestamp(ep["fim"])
        mask_rows.append({"episodio_externo": ep["nome"], "motivo": ep["motivo"],
                          "mascara_inicio": (t0 - pd.DateOffset(months=MESES_ANTES_EXTERNA)).strftime("%Y-%m"),
                          "mascara_fim": t1.strftime("%Y-%m")})
    # quantos meses positivos domesticos foram retirados pela mascara
    retirados = {}
    for h, (a, b) in HORIZONTES.items():
        y_sem = alvo(idx, a, b, pd.Series(False, index=idx))
        retirados[h] = int(((y_sem == 1) & mask).sum())

    fora_blocos_global = np.ones(len(idx), dtype=bool)
    for ep in DOMESTICAS:
        t0, t1 = pd.Timestamp(ep["inicio"]), pd.Timestamp(ep["fim"])
        fora_blocos_global &= ~((idx >= t0 - pd.DateOffset(months=48)) & (idx <= t1))

    resultados = []
    loeo_preds, exp_preds = {}, {}
    for h, (a, b) in HORIZONTES.items():
        y = alvos[h]
        lp, folds = loeo(X, y, a, b)
        ep_ = expanding(X, y, b)
        loeo_preds[h], exp_preds[h] = lp, ep_
        for m in LIMIARES:
            # LOEO: meses dentro das janelas domesticas vem da dobra que deixou aquele episodio de fora;
            # negativos fora dessas janelas vem da janela expansiva (estritamente causal), para nao usar
            # negativos que estavam no proprio treino da dobra.
            hyb = lp[m].copy()
            fora = fora_blocos_global & (y.values == 0)
            hyb[fora] = ep_[m][fora]
            for val_nome, pr in [("LOEO", hyb), ("Expansiva", ep_[m])]:
                mm = avaliar(pr, y, LIMIARES[m])
            # placeholder
                resultados.append({"horizonte": h, "validacao": val_nome,
                                   "modelo": {"kr": "Indice Composto (Kaminsky-Reinhart)", "logit": "Logit Regularizado (L2)", "probit": "Probit"}[m],
                                   "auc": r3(mm["auc"]), "acerto": r3(mm["tpr"]), "alarme_falso": r3(mm["fpr"]),
                                   "nsr": r3(mm["nsr"]), "meses_avaliados": mm["n"], "meses_positivos": mm["pos"]})
    df_res = pd.DataFrame(resultados)
    df_res.to_csv(OUT_DIR / "comparacao_modelos_horizontes.csv", index=False)

    # indicadores individuais: LOEO e expansiva, 24-48m; tambem dentro da amostra (referencia)
    y = alvos["24-48m"]; y12 = alvos["12-24m"]
    uni = []
    for k, mt in meta.items():
        xo = feats[k] * mt["sinal_esperado"]
        Xk = xo.to_frame(k)
        # LOEO univariado com o proprio valor orientado (AUC independe de escala)
        lp, _ = loeo(Xk, y, 24, 48)
        # para univariado, usar o valor orientado nos meses de teste LOEO
        test_mask = pd.Series(False, index=idx)
        for ep in DOMESTICAS:
            t0, t1 = pd.Timestamp(ep["inicio"]), pd.Timestamp(ep["fim"])
            test_mask |= (idx >= t0 - pd.DateOffset(months=48)) & (idx <= t1)
        dlo = pd.DataFrame({"x": xo[test_mask.values], "y": y[test_mask.values]}).dropna()
        dall = pd.DataFrame({"x": xo, "y": y}).dropna()
        d12 = pd.DataFrame({"x": xo, "y": y12}).dropna()
        fit = v1.fit_kr_threshold(xo, y)
        s_clean = feats[k].dropna()
        last_val = float(s_clean.iloc[-1]) if len(s_clean) else np.nan
        last_ori = last_val * mt["sinal_esperado"]
        pct = float((xo.dropna() <= last_ori).mean() * 100) if pd.notna(last_ori) else np.nan
        if fit and pd.notna(last_ori) and last_ori >= fit["thr"]:
            st = "ALERTA"
        elif pd.notna(pct) and pct >= 70:
            st = "ATENCAO"
        else:
            st = "NORMAL"
        uni.append({"indicador": k, "rotulo": mt["rotulo"], "area": mt["area"], "sinal_esperado": mt["sinal_esperado"],
                    "obs_validas": int(len(s_clean)),
                    "loeo_auc_24_48": r3(auc_seguro(dlo["y"], dlo["x"])) if len(dlo) else None,
                    "loeo_meses": int(len(dlo)), "loeo_positivos": int(dlo["y"].sum()) if len(dlo) else 0,
                    "is_auc_24_48": r3(auc_seguro(dall["y"], dall["x"])) if len(dall) else None,
                    "is_nsr_24_48": r3(fit["nsr"]) if fit else None,
                    "is_auc_12_24": r3(auc_seguro(d12["y"], d12["x"])) if len(d12) else None,
                    "ultima_data": s_clean.index[-1].strftime("%Y-%m") if len(s_clean) else "",
                    "ultimo_valor": r3(last_val), "percentil_risco_atual": round(pct, 1) if pd.notna(pct) else None,
                    "status_atual_2026": st})
    df_uni = pd.DataFrame(uni).sort_values(["loeo_auc_24_48", "is_auc_24_48"], ascending=False, na_position="last").reset_index(drop=True)
    df_uni.to_csv(OUT_DIR / "desempenho_indicadores.csv", index=False)

    # antecedencia por episodio domestico (LOEO 24-48m)
    nomes = {"kr": "Indice Composto KR (24-48m)", "logit": "Logit L2 (24-48m)", "probit": "Probit (24-48m)"}
    leads = []
    for m in LIMIARES:
        leads += antecedencia(loeo_preds["24-48m"][m], LIMIARES[m], nomes[m])
    for m in LIMIARES:
        leads += antecedencia(loeo_preds["12-24m"][m], LIMIARES[m], nomes[m].replace("24-48m", "12-24m"))
    df_leads = pd.DataFrame(leads)
    df_leads.to_csv(OUT_DIR / "backtest_recessoes.csv", index=False)

    # leitura atual: modelo final treinado com todos os meses rotulados e nao mascarados
    leitura = {}
    finais = {}
    for h in ["24-48m", "12-24m"]:
        yy = alvos[h]
        tr = yy.notna().values
        ult = X.iloc[[-1]]
        # ultima linha com dados: usar a ultima data em que ao menos metade dos fixos existe
        ok_rows = X[fixos].notna().sum(axis=1) >= max(2, len(fixos) // 2)
        last_i = np.where(ok_rows.values)[0][-1]
        res = ajustar(X[tr], yy[tr], X.iloc[[last_i]])
        finais[h] = {m: r3(res[m][0]) for m in LIMIARES}
        finais[h]["data"] = idx[last_i].strftime("%Y-%m")
    leitura["modelos_finais"] = finais

    # serie historica do modelo final (dentro da amostra) para os graficos, mais LOEO
    yy = alvos["24-48m"]; tr = yy.notna().values
    hist = ajustar(X[tr], yy[tr], X)
    scores = pd.DataFrame({f"final_{m}_24_48": hist[m] for m in LIMIARES}, index=idx)
    for m in LIMIARES:
        scores[f"loeo_{m}_24_48"] = loeo_preds["24-48m"][m]
        scores[f"expansiva_{m}_24_48"] = exp_preds["24-48m"][m]
    scores["mascara_externas"] = mask.astype(int)
    scores["alvo_domestico_24_48"] = yy
    scores.to_csv(OUT_DIR / "scores_mensais_v2.csv", index_label="date")

    alertas = df_uni[df_uni["status_atual_2026"] == "ALERTA"][["indicador", "rotulo", "area", "ultima_data", "ultimo_valor", "percentil_risco_atual"]].to_dict("records")
    atencao = df_uni[df_uni["status_atual_2026"] == "ATENCAO"][["indicador", "rotulo", "area", "ultima_data", "ultimo_valor", "percentil_risco_atual"]].to_dict("records")
    leitura.update({"limiares": LIMIARES, "n_alerta": len(alertas), "n_atencao": len(atencao), "n_total": int(len(df_uni)),
                    "indicadores_em_alerta": alertas, "indicadores_em_atencao": atencao})

    # comparacao v1 x v2
    v1c = pd.read_csv(V1_DIR / "comparacao_modelos_horizontes.csv")
    comp = []
    for _, r in v1c[v1c["cenario"].isin(["24-48m (Todas CODACE)", "12-24m (Todas CODACE)"])].iterrows():
        comp.append({"versao": "v1 (todas as recessoes CODACE)", "horizonte": r["cenario"].split(" ")[0], "validacao": "Expansiva",
                     "modelo": r["modelo"], "auc": r["oos_auc"], "acerto": r["oos_hit_rate"], "alarme_falso": r["oos_false_alarm"]})
    for _, r in df_res[df_res["horizonte"].isin(["24-48m", "12-24m"])].iterrows():
        comp.append({"versao": "v2 (so recessoes domesticas)", "horizonte": r["horizonte"], "validacao": r["validacao"],
                     "modelo": r["modelo"], "auc": r["auc"], "acerto": r["acerto"], "alarme_falso": r["alarme_falso"]})
    df_comp = pd.DataFrame(comp)
    df_comp.to_csv(OUT_DIR / "comparacao_v1_v2.csv", index=False)

    # ---------------- graficos ----------------
    fig, ax = plt.subplots(figsize=(10, 4.6))
    s = pd.Series(hist["kr"], index=idx)
    ax.plot(idx, s.values, color="#999999", lw=1.1, label="Indice composto, modelo final (dentro da amostra)")
    ax.plot(idx, loeo_preds["24-48m"]["kr"].values, color="#111111", lw=1.8, marker="o", ms=2.5, label="Indice composto, leave-one-episode-out")
    ax.axhline(LIMIARES["kr"], color="#555555", ls="--", lw=1.0, label="Limiar de alerta (0,35)")
    shade(ax)
    ax.set_ylim(-0.02, 1.05)
    ax.set_title("Indice Composto (24 a 48 meses) — recessoes domesticas (cheias) e externas (hachuradas)", fontweight="bold", fontsize=10)
    ax.set_ylabel("Proporcao ponderada de sinais ativos")
    ax.grid(True, axis="y"); ax.legend(frameon=False, loc="upper left", fontsize=8)
    fig.tight_layout(); fig.savefig(GRAF_DIR / "01_indice_composto_recessoes.png", dpi=300); plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.plot(idx, np.array(hist["logit"]) * 100, color="#999999", lw=1.0, label="Logit, modelo final")
    ax.plot(idx, loeo_preds["24-48m"]["logit"].values * 100, color="#111111", lw=1.7, label="Logit, leave-one-episode-out")
    ax.plot(idx, loeo_preds["24-48m"]["probit"].values * 100, color="#444444", lw=1.4, ls="--", label="Probit, leave-one-episode-out")
    ax.axhline(50, color="#888888", ls=":", lw=1.0)
    shade(ax)
    ax.set_ylim(-2, 102)
    ax.set_title("Probabilidade de recessao domestica em 24 a 48 meses (%)", fontweight="bold")
    ax.set_ylabel("Probabilidade (%)"); ax.grid(True, axis="y"); ax.legend(frameon=False, loc="upper left", fontsize=8)
    fig.tight_layout(); fig.savefig(GRAF_DIR / "02_probabilidade_probit_logit.png", dpi=300); plt.close(fig)

    top = df_uni.dropna(subset=["loeo_auc_24_48"]).head(12).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 5.2))
    bars = ax.barh(top["rotulo"], top["loeo_auc_24_48"], color="#333333", edgecolor="#111111")
    ax.axvline(0.5, color="#777777", ls="--", lw=1.0, label="Acaso (AUC = 0,50)")
    for bb, val in zip(bars, top["loeo_auc_24_48"]):
        ax.text(val + 0.01, bb.get_y() + bb.get_height() / 2, f"{val:.2f}", va="center", fontsize=9)
    ax.set_xlim(0, 1.08)
    ax.set_title("Indicadores individuais — AUC leave-one-episode-out, 24 a 48 meses (recessoes domesticas)", fontweight="bold", fontsize=10)
    ax.set_xlabel("AUC (0,50 = acaso)"); ax.grid(True, axis="x"); ax.legend(frameon=False, loc="lower right")
    fig.tight_layout(); fig.savefig(GRAF_DIR / "03_ranking_indicadores_auc_nsr.png", dpi=300); plt.close(fig)

    tn = df_uni.dropna(subset=["percentil_risco_atual"]).sort_values("percentil_risco_atual", ascending=False).head(14).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 5.5))
    sh = ["#111111" if s_ == "ALERTA" else ("#666666" if s_ == "ATENCAO" else "#bbbbbb") for s_ in tn["status_atual_2026"]]
    bars = ax.barh(tn["rotulo"], tn["percentil_risco_atual"], color=sh, edgecolor="#111111")
    for bb, val, s_ in zip(bars, tn["percentil_risco_atual"], tn["status_atual_2026"]):
        ax.text(val + 1.0, bb.get_y() + bb.get_height() / 2, f"{val:.0f}% ({s_})", va="center", fontsize=8.5)
    ax.set_xlim(0, 118)
    ax.set_title("Termometro atual do Brasil (fim de 2026) — percentil historico de risco", fontweight="bold")
    ax.set_xlabel("Percentil historico no sentido de risco"); ax.grid(True, axis="x")
    fig.tight_layout(); fig.savefig(GRAF_DIR / "04_sinal_atual_brasil_2026.png", dpi=300); plt.close(fig)

    piv = df_comp[df_comp["horizonte"] == "24-48m"].copy()
    piv["rotulo"] = piv["versao"].str[:2] + " " + piv["validacao"] + "\n" + piv["modelo"].str.replace("Indice Composto (Kaminsky-Reinhart)", "Composto").str.replace("Logit Regularizado (L2)", "Logit").str.replace("Probit", "Probit")
    fig, ax = plt.subplots(figsize=(10, 4.8))
    vals = piv["auc"].fillna(0).astype(float).values
    cols = ["#bbbbbb" if v.startswith("v1") else "#333333" for v in piv["versao"]]
    ax.bar(range(len(vals)), vals, color=cols, edgecolor="#111111")
    for i, v in enumerate(vals):
        ax.text(i, v + 0.01, f"{v:.2f}", ha="center", fontsize=8.5)
    ax.axhline(0.5, color="#444444", ls="--", lw=1.0)
    ax.set_xticks(range(len(vals))); ax.set_xticklabels(piv["rotulo"], fontsize=7.5)
    ax.set_ylim(0, 1.05); ax.set_ylabel("AUC")
    ax.set_title("Comparacao v1 (todas as recessoes) x v2 (so recessoes domesticas), 24 a 48 meses", fontweight="bold", fontsize=10)
    ax.grid(True, axis="y")
    fig.tight_layout(); fig.savefig(GRAF_DIR / "05_comparacao_horizontes.png", dpi=300); plt.close(fig)

    # ---------------- planilha ----------------
    wb = openpyxl.Workbook(); wb.remove(wb.active)

    def add_sheet(name, df):
        ws = wb.create_sheet(title=name[:31])
        ws.append(list(df.columns))
        for c in range(1, len(df.columns) + 1):
            cell = ws.cell(row=1, column=c)
            cell.font = Font(bold=True, color="FFFFFF"); cell.fill = PatternFill("solid", fgColor="222222")
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        for row in df.itertuples(index=False):
            ws.append([None if (isinstance(v_, float) and np.isnan(v_)) else v_ for v_ in row])
        for col in ws.columns:
            ws.column_dimensions[col[0].column_letter].width = min(max(max(len(str(c.value or "")) for c in col) + 3, 12), 50)

    resumo = [
        {"Metrica": "Versao", "Valor": "v2 — apenas recessoes CODACE de origem domestica (2001, 2003, 2014-2016)"},
        {"Metrica": "Excluidas (origem externa)", "Valor": "1995, 1998-1999, 2008-2009, 2020 (pandemia)"},
        {"Metrica": "Mascara de episodios externos ligada", "Valor": "sim" if MASCARAR_EXTERNAS else "nao"},
        {"Metrica": "Meses mascarados", "Valor": int(mask.sum())},
        {"Metrica": "Meses avaliaveis 24-48m / positivos", "Valor": f"{contagem['24-48m']['meses_avaliaveis']} / {contagem['24-48m']['meses_positivos']}"},
        {"Metrica": "Positivos 24-48m retirados pela mascara", "Valor": retirados["24-48m"]},
        {"Metrica": "Meses avaliaveis 12-24m / positivos", "Valor": f"{contagem['12-24m']['meses_avaliaveis']} / {contagem['12-24m']['meses_positivos']}"},
        {"Metrica": "Indicadores do modelo multivariado (fixos)", "Valor": ", ".join(fixos)},
    ]
    for h in ["24-48m"]:
        for m, lab in [("kr", "KR"), ("logit", "Logit"), ("probit", "Probit")]:
            resumo.append({"Metrica": f"Leitura atual {h} — {lab} (modelo final)", "Valor": f"{finais[h][m]} ({finais[h]['data']})"})
    add_sheet("Resumo_Executivo", pd.DataFrame(resumo))
    add_sheet("Comparacao_v1_v2", df_comp)
    add_sheet("Modelos_Horizontes_v2", df_res)
    add_sheet("Desempenho_Indicadores", df_uni)
    add_sheet("Backtest_Domesticas", df_leads)
    add_sheet("Mascara_Externas", pd.DataFrame(mask_rows))
    add_sheet("Leitura_Atual_2026", df_uni[["indicador", "rotulo", "area", "ultima_data", "ultimo_valor", "percentil_risco_atual", "status_atual_2026"]])
    if (V1_DIR / "indicadores_candidatos.csv").exists():
        add_sheet("Mapeamento_446_Estudos", pd.read_csv(V1_DIR / "indicadores_candidatos.csv"))
    wb.save(OUT_DIR / "indicadores.xlsx")

    out = {
        "versao": "v2",
        "alvo": {"domesticas": DOMESTICAS, "externas_excluidas": EXTERNAS, "mascara_ligada": MASCARAR_EXTERNAS,
                 "regra_mascara": "48 meses antes do inicio de cada episodio externo mais o proprio episodio, retirados de positivos e negativos",
                 "mascara": mask_rows, "meses_mascarados": int(mask.sum()), "positivos_retirados_pela_mascara": retirados,
                 "contagem_alvos": contagem},
        "indicadores_fixos_multivariados": fixos,
        "modelos_horizontes": df_res.where(pd.notna(df_res), None).to_dict("records"),
        "comparacao_v1_v2": df_comp.where(pd.notna(df_comp), None).to_dict("records"),
        "top_10_indicadores_loeo_24_48": df_uni.head(10).where(pd.notna(df_uni.head(10)), None).to_dict("records"),
        "backtest_recessoes_domesticas": df_leads.where(pd.notna(df_leads), None).to_dict("records"),
        "leitura_atual_2026": leitura,
        "periodo_painel": {"inicio": idx.min().strftime("%Y-%m"), "fim": idx.max().strftime("%Y-%m"), "meses": int(len(idx))},
    }
    (OUT_DIR / "resultados_modelo.json").write_text(json.dumps(out, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print("[03v2] Concluido.")
    print(df_res.to_string())
    print(df_leads.to_string())
    print(df_uni.head(10)[["rotulo", "loeo_auc_24_48", "is_auc_24_48", "status_atual_2026"]].to_string())
    print(json.dumps(finais))


if __name__ == "__main__":
    main()
