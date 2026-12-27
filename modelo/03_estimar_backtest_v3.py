#!/usr/bin/env python3
"""Etapa 3 (v3): mesmo desenho domestico da v2 (recessoes 2001, 2003, 2014-2016; episodios externos
1995, 1998-1999, 2008-2009 e 2020 mascarados), mas com horizonte-alvo de 12 a 24 meses.

Mascaras testadas:
  - mascara de 48 meses antes de cada episodio externo (a mesma da v2, usada como principal);
  - mascara de 24 meses antes de cada episodio externo (variante).
Em ambas, os meses do proprio episodio externo tambem sao mascarados, e a mascara retira positivos e negativos.

Validacao: leave-one-episode-out (LOEO) hibrida igual a v2 (janelas domesticas previstas pela dobra que
deixou o episodio de fora; negativos fora das janelas domesticas previstos pela janela expansiva causal)
e janela expansiva pura.
Sem uso de IA: todas as tabelas e o texto sao gerados por calculo em Python.
"""
import importlib.util
import json
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "resultado_modelo"
V1 = OUT / "v1_todas_recessoes"
V2 = OUT / "v2_domesticas_24_48"
V3 = OUT / "v3_domesticas_12_24"
GRAF = V3 / "graficos"

spec = importlib.util.spec_from_file_location("v2mod", ROOT / "modelo" / "03_estimar_backtest_v2.py")
v2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v2)
v1 = v2.v1

DOM, EXT = v2.DOMESTICAS, v2.EXTERNAS
FIXOS, LIM = v2.FIXOS, v2.LIMIARES
NOMES = {"kr": "Indice Composto (Kaminsky-Reinhart)", "logit": "Logit Regularizado (L2)", "probit": "Probit"}
FAM = ["endividamento_fam_nivel", "endividamento_fam_var24m", "comprometimento_renda_fam"]


def guardar_v2():
    if V2.exists():
        return
    V2.mkdir(parents=True)
    for p in OUT.iterdir():
        if p.name in (V1.name, V2.name, V3.name):
            continue
        if p.is_dir():
            shutil.copytree(p, V2 / p.name)
        else:
            shutil.copy2(p, V2 / p.name)


def mascara(index, meses):
    m = pd.Series(False, index=index)
    for ep in EXT:
        t0, t1 = pd.Timestamp(ep["inicio"]), pd.Timestamp(ep["fim"])
        m |= (index >= t0 - pd.DateOffset(months=meses)) & (index <= t1)
    return m


def blocos_domesticos(idx):
    dentro = np.zeros(len(idx), dtype=bool)
    for ep in DOM:
        t0, t1 = pd.Timestamp(ep["inicio"]), pd.Timestamp(ep["fim"])
        dentro |= (idx >= t0 - pd.DateOffset(months=48)) & (idx <= t1)
    return dentro


def rodar(X, y, hmax):
    lp, folds = v2.loeo(X, y, None, hmax)
    ep_ = v2.expanding(X, y, hmax)
    dentro = blocos_domesticos(X.index)
    rows, hybs = [], {}
    for m in LIM:
        hyb = lp[m].copy()
        fora = (~dentro) & (y.values == 0)
        hyb[fora] = ep_[m][fora]
        hybs[m] = hyb
        for vn, pr in [("LOEO", hyb), ("Expansiva", ep_[m])]:
            mm = v2.avaliar(pr, y, LIM[m])
            rows.append({"validacao": vn, "modelo": NOMES[m], "auc": v2.r3(mm["auc"]), "acerto": v2.r3(mm["tpr"]),
                         "alarme_falso": v2.r3(mm["fpr"]), "meses_avaliados": mm["n"], "meses_positivos": mm["pos"]})
    return rows, hybs, ep_, folds


def antecedencia(score, thr, lo, hi):
    """Primeiro sinal sustentado (2 meses seguidos) entre 'hi' e 'lo' meses antes do inicio."""
    out = []
    for ep in DOM:
        t0 = pd.Timestamp(ep["inicio"])
        sub = score.loc[(score.index >= t0 - pd.DateOffset(months=hi)) & (score.index <= t0 - pd.DateOffset(months=lo))].dropna()
        if len(sub) < 4:
            out.append({"recessao": ep["nome"], "sinalizou": "sem avaliacao", "antecedencia_meses": None, "meses_com_previsao": int(len(sub))})
            continue
        above = (sub >= thr).astype(int)
        hits = sub.index[above.rolling(2).sum() >= 2]
        if len(hits):
            lead = (t0.year - hits[0].year) * 12 + (t0.month - hits[0].month)
            out.append({"recessao": ep["nome"], "sinalizou": "SIM", "antecedencia_meses": int(lead), "meses_com_previsao": int(len(sub))})
        else:
            out.append({"recessao": ep["nome"], "sinalizou": "NAO", "antecedencia_meses": None, "meses_com_previsao": int(len(sub)),
                        "pico": v2.r3(sub.max())})
    return out


def auc_uni(x, y, sel=None):
    d = pd.DataFrame({"x": x, "y": y})
    if sel is not None:
        d = d[sel]
    d = d.dropna()
    return v2.auc_seguro(d["y"], d["x"]), int(len(d)), int(d["y"].sum())


def main():
    guardar_v2()
    V3.mkdir(parents=True, exist_ok=True)
    GRAF.mkdir(parents=True, exist_ok=True)
    v1.setup_grayscale_style()
    panel = pd.read_csv(V1 / "painel_mensal.csv", parse_dates=["date"], index_col="date")
    feats, meta = v1.build_features(panel)
    idx = feats.index
    fixos = [k for k in FIXOS if k in feats.columns]
    X = v2.orientado(feats, meta, fixos)

    masks = {"mascara_48m": mascara(idx, 48), "mascara_24m": mascara(idx, 24)}
    res_rows, leads_rows = [], []
    guard = {}
    for mnome, mk in masks.items():
        for hnome, (a, b) in {"12-24m": (12, 24), "24-48m": (24, 48)}.items():
            y = v2.alvo(idx, a, b, mk)
            rows, hybs, ep_, folds = rodar(X, y, b)
            guard[(mnome, hnome)] = {"y": y, "hybs": hybs, "exp": ep_}
            for r in rows:
                res_rows.append({"mascara": mnome, "horizonte": hnome, "meses_mascarados": int(mk.sum()), **r})
            lo, hi = (12, 24) if hnome == "12-24m" else (1, 48)
            for m in LIM:
                for L in antecedencia(hybs[m], LIM[m], lo, hi):
                    leads_rows.append({"mascara": mnome, "horizonte": hnome, "modelo": NOMES[m],
                                       "janela_busca": f"{lo}-{hi} meses antes", **L})
    df_res = pd.DataFrame(res_rows)
    df_leads = pd.DataFrame(leads_rows)
    df_res.to_csv(V3 / "modelos_v3_mascaras.csv", index=False)
    df_leads.to_csv(V3 / "antecedencia_v3.csv", index=False)

    # comparacao lado a lado: v2 (24-48m, mascara 48m) x v3 (12-24m, mascaras 48m e 24m), LOEO
    comp = []
    v2res = pd.read_csv(V2 / "comparacao_modelos_horizontes.csv")
    for _, r in v2res[v2res["horizonte"] == "24-48m"].iterrows():
        comp.append({"versao": "v2", "horizonte": "24-48m", "mascara": "mascara_48m", "validacao": r["validacao"],
                     "modelo": r["modelo"], "auc": r["auc"], "acerto": r["acerto"], "alarme_falso": r["alarme_falso"],
                     "meses_avaliados": r["meses_avaliados"], "meses_positivos": r["meses_positivos"]})
    for _, r in df_res[df_res["horizonte"] == "12-24m"].iterrows():
        comp.append({"versao": "v3", "horizonte": "12-24m", "mascara": r["mascara"], "validacao": r["validacao"],
                     "modelo": r["modelo"], "auc": r["auc"], "acerto": r["acerto"], "alarme_falso": r["alarme_falso"],
                     "meses_avaliados": r["meses_avaliados"], "meses_positivos": r["meses_positivos"]})
    # v3 tambem reestima 24-48m para checar reprodutibilidade da v2
    for _, r in df_res[(df_res["horizonte"] == "24-48m") & (df_res["mascara"] == "mascara_48m")].iterrows():
        comp.append({"versao": "v3-reestimativa", "horizonte": "24-48m", "mascara": "mascara_48m", "validacao": r["validacao"],
                     "modelo": r["modelo"], "auc": r["auc"], "acerto": r["acerto"], "alarme_falso": r["alarme_falso"],
                     "meses_avaliados": r["meses_avaliados"], "meses_positivos": r["meses_positivos"]})
    df_comp = pd.DataFrame(comp)
    df_comp.to_csv(V3 / "comparacao_v2_v3.csv", index=False)

    # ---------------- indicadores individuais, 12-24m, mascara 48m (principal) ----------------
    y12 = guard[("mascara_48m", "12-24m")]["y"]
    y48 = guard[("mascara_48m", "24-48m")]["y"]
    y12_m24 = guard[("mascara_24m", "12-24m")]["y"]
    dentro = blocos_domesticos(idx)
    uni = []
    for k, mt in meta.items():
        xo = feats[k] * mt["sinal_esperado"]
        a_all, n_all, p_all = auc_uni(xo, y12)
        a_win, _, _ = auc_uni(xo, y12, dentro)
        a_m24, _, _ = auc_uni(xo, y12_m24)
        a_48, _, _ = auc_uni(xo, y48)
        fold_aucs = {}
        for ep in DOM:
            t0, t1 = pd.Timestamp(ep["inicio"]), pd.Timestamp(ep["fim"])
            bloco = (idx >= t0 - pd.DateOffset(months=48)) & (idx <= t1)
            # dobra: AUC do indicador nos meses fora do bloco do episodio (o que o treino veria)
            fa, _, fp = auc_uni(xo, y12, ~bloco)
            fold_aucs[ep["nome"]] = v2.r3(fa)
        vals = [v for v in fold_aucs.values() if v is not None]
        estavel = bool(len(vals) == 3 and min(vals) > 0.5)
        s_clean = feats[k].dropna()
        last = float(s_clean.iloc[-1]) if len(s_clean) else np.nan
        pct = float((xo.dropna() <= last * mt["sinal_esperado"]).mean() * 100) if pd.notna(last) else np.nan
        uni.append({"indicador": k, "rotulo": mt["rotulo"], "area": mt["area"], "sinal_esperado": mt["sinal_esperado"],
                    "auc_12_24_todos_meses": v2.r3(a_all), "meses": n_all, "positivos": p_all,
                    "auc_12_24_janelas_domesticas": v2.r3(a_win),
                    "auc_12_24_mascara_24m": v2.r3(a_m24),
                    "auc_24_48_todos_meses": v2.r3(a_48),
                    "auc_dobra_sem_2001": fold_aucs["2001"], "auc_dobra_sem_2003": fold_aucs["2003"],
                    "auc_dobra_sem_2014_2016": fold_aucs["2014-2016"],
                    "estavel_acima_acaso_nas_3_dobras": "sim" if estavel else "nao",
                    "ultima_data": s_clean.index[-1].strftime("%Y-%m") if len(s_clean) else "",
                    "ultimo_valor": v2.r3(last), "percentil_risco_atual": round(pct, 1) if pd.notna(pct) else None})
    df_uni = pd.DataFrame(uni).sort_values("auc_12_24_todos_meses", ascending=False, na_position="last").reset_index(drop=True)
    df_uni.to_csv(V3 / "indicadores_12_24.csv", index=False)

    # ---------------- endividamento das familias ----------------
    fam_rows = []
    for k in FAM:
        if k not in feats:
            continue
        xo = feats[k] * meta[k]["sinal_esperado"]
        row = {"indicador": k, "rotulo": meta[k]["rotulo"], "inicio_serie": feats[k].dropna().index.min().strftime("%Y-%m")}
        for mnome, mk in masks.items():
            for hnome, (a, b) in {"12-24m": (12, 24), "24-48m": (24, 48)}.items():
                y = v2.alvo(idx, a, b, mk)
                au, n, p = auc_uni(xo, y)
                row[f"auc_{hnome}_{mnome}"] = v2.r3(au)
                row[f"meses_{hnome}_{mnome}"] = n
                row[f"positivos_{hnome}_{mnome}"] = p
        s_clean = feats[k].dropna()
        row["ultima_data"] = s_clean.index[-1].strftime("%Y-%m")
        row["ultimo_valor"] = v2.r3(s_clean.iloc[-1])
        row["percentil_atual"] = round(float((s_clean <= s_clean.iloc[-1]).mean() * 100), 1)
        row["maximo_historico"] = v2.r3(s_clean.max())
        fam_rows.append(row)
    df_fam = pd.DataFrame(fam_rows)
    df_fam.to_csv(V3 / "endividamento_familias_auc.csv", index=False)

    # comportamento antes de cada episodio domestico (valores observados, sem defasagem de publicacao)
    traj = []
    for ep in DOM:
        t0 = pd.Timestamp(ep["inicio"])
        for lead in [48, 36, 24, 18, 12, 6, 0]:
            d = t0 - pd.DateOffset(months=lead)
            rec = {"recessao": ep["nome"], "meses_antes": lead, "data": d.strftime("%Y-%m")}
            for c in ["endividamento_familias", "comprometimento_renda_fam"]:
                rec[c] = v2.r3(panel[c].get(d, np.nan)) if d in panel.index else None
            if d in panel.index and (d - pd.DateOffset(months=24)) in panel.index:
                rec["endividamento_var24m"] = v2.r3(panel["endividamento_familias"].get(d, np.nan) - panel["endividamento_familias"].get(d - pd.DateOffset(months=24), np.nan))
            traj.append(rec)
    df_traj = pd.DataFrame(traj)
    df_traj.to_csv(V3 / "endividamento_familias_trajetoria.csv", index=False)

    # primeiro cruzamento de limiar KR do endividamento antes de cada episodio (dentro da amostra, referencia)
    cruz = []
    for k in FAM:
        if k not in feats:
            continue
        xo = feats[k] * meta[k]["sinal_esperado"]
        for hnome, y in [("12-24m", y12), ("24-48m", y48)]:
            fit = v1.fit_kr_threshold(xo, y)
            for ep in DOM:
                t0 = pd.Timestamp(ep["inicio"])
                sub = xo.loc[(xo.index >= t0 - pd.DateOffset(months=48)) & (xo.index <= t0 - pd.DateOffset(months=1))].dropna()
                rec = {"indicador": k, "horizonte_limiar": hnome, "recessao": ep["nome"],
                       "limiar_orientado": v2.r3(fit["thr"]) if fit else None, "meses_com_dado": int(len(sub))}
                if fit and len(sub):
                    hits = sub.index[sub >= fit["thr"]]
                    rec["primeiro_mes_acima_limiar"] = hits[0].strftime("%Y-%m") if len(hits) else None
                    rec["antecedencia_meses"] = int((t0.year - hits[0].year) * 12 + (t0.month - hits[0].month)) if len(hits) else None
                    rec["valor_24m_antes"] = v2.r3(feats[k].get(t0 - pd.DateOffset(months=24), np.nan))
                    rec["valor_12m_antes"] = v2.r3(feats[k].get(t0 - pd.DateOffset(months=12), np.nan))
                cruz.append(rec)
    df_cruz = pd.DataFrame(cruz)
    df_cruz.to_csv(V3 / "endividamento_familias_limiares.csv", index=False)

    # adicionar / remover endividamento das familias nos modelos conjuntos
    abl = []
    fam_ok = [k for k in FAM if k in feats]
    variantes = {"fixos (v2/v3)": fixos, "fixos + endividamento familias": fixos + fam_ok,
                 "fixos sem credito/PIB": [k for k in fixos if not k.startswith("credito_pib")],
                 "fixos sem credito/PIB + endividamento familias": [k for k in fixos if not k.startswith("credito_pib")] + fam_ok}
    periodo_fam = feats[fam_ok[0]].dropna().index.min() if fam_ok else None
    for vnome, keys in variantes.items():
        Xv = v2.orientado(feats, meta, keys)
        for hnome in ["12-24m", "24-48m"]:
            y = guard[("mascara_48m", hnome)]["y"]
            rows, hybs, _, _ = rodar(Xv, y, 24 if hnome == "12-24m" else 48)
            for r in rows:
                if r["validacao"] == "LOEO" and r["modelo"] != NOMES["kr"]:
                    abl.append({"variante": vnome, "amostra": "todos os meses avaliaveis", "horizonte": hnome, **r})
            # mesma amostra: apenas meses a partir do inicio da serie de endividamento
            if periodo_fam is not None:
                ysub = y.copy()
                ysub[ysub.index < periodo_fam + pd.DateOffset(months=2)] = np.nan
                for m in ["logit", "probit"]:
                    mm = v2.avaliar(hybs[m], ysub, LIM[m])
                    abl.append({"variante": vnome, "amostra": f"meses desde {periodo_fam:%Y-%m}", "horizonte": hnome,
                                "validacao": "LOEO", "modelo": NOMES[m], "auc": v2.r3(mm["auc"]), "acerto": v2.r3(mm["tpr"]),
                                "alarme_falso": v2.r3(mm["fpr"]), "meses_avaliados": mm["n"], "meses_positivos": mm["pos"]})
    df_abl = pd.DataFrame(abl)
    df_abl.to_csv(V3 / "endividamento_familias_ablacao.csv", index=False)

    # ---------------- leitura atual 12-24m e 24-48m ----------------
    atual = []
    scores_now = {}
    for hnome in ["12-24m", "24-48m"]:
        y = guard[("mascara_48m", hnome)]["y"]
        tr = y.notna().values
        ok_rows = X[fixos].notna().sum(axis=1) >= max(2, len(fixos) // 2)
        last_i = np.where(ok_rows.values)[0][-1]
        fin = v2.ajustar(X[tr], y[tr], X.iloc[[last_i]])
        for m in LIM:
            atual.append({"horizonte": hnome, "modelo": NOMES[m], "data": idx[last_i].strftime("%Y-%m"),
                          "leitura_modelo_final": v2.r3(fin[m][0]),
                          "leitura_expansiva": v2.r3(guard[("mascara_48m", hnome)]["exp"][m].iloc[last_i]),
                          "limiar": LIM[m],
                          "acima_do_limiar": "sim" if pd.notna(fin[m][0]) and fin[m][0] >= LIM[m] else "nao"})
        scores_now[hnome] = pd.Series({m: fin[m][0] for m in LIM})
    df_atual = pd.DataFrame(atual)
    df_atual.to_csv(V3 / "leitura_atual_v3.csv", index=False)

    # series mensais
    sc = pd.DataFrame(index=idx)
    for hnome in ["12-24m", "24-48m"]:
        for m in LIM:
            sc[f"loeo_{m}_{hnome}"] = guard[("mascara_48m", hnome)]["hybs"][m]
    for k in FAM:
        if k in feats:
            sc[k] = feats[k]
    sc["mascara_48m"] = masks["mascara_48m"].astype(int)
    sc["mascara_24m"] = masks["mascara_24m"].astype(int)
    sc.to_csv(V3 / "scores_mensais_v3.csv", index_label="date")

    # ---------------- graficos ----------------
    def shade(ax):
        v2.shade(ax)

    fig, ax = plt.subplots(figsize=(10, 4.6))
    for m, c, ls in [("kr", "#111111", "-"), ("logit", "#555555", "--"), ("probit", "#888888", ":")]:
        s = guard[("mascara_48m", "12-24m")]["hybs"][m]
        ax.plot(idx, s.values * (1 if m == "kr" else 1), color=c, ls=ls, lw=1.5, label=NOMES[m])
    ax.axhline(0.35, color="#333333", lw=0.8, ls="-.")
    shade(ax)
    ax.set_ylim(-0.02, 1.05)
    ax.set_title("Horizonte de 12 a 24 meses, recessoes domesticas — previsoes leave-one-episode-out", fontweight="bold", fontsize=10)
    ax.legend(frameon=False, fontsize=8, loc="upper left"); ax.grid(True, axis="y")
    fig.tight_layout(); fig.savefig(GRAF / "01_modelos_12_24.png", dpi=300); plt.close(fig)

    piv = df_comp[(df_comp["validacao"] == "LOEO") & (df_comp["versao"] != "v3-reestimativa")].copy()
    piv["rot"] = piv["versao"] + " " + piv["horizonte"] + "\n" + piv["mascara"].str.replace("mascara_", "mascara ") + "\n" + piv["modelo"].map({v: k for k, v in NOMES.items()})
    fig, ax = plt.subplots(figsize=(10, 4.8))
    vals = piv["auc"].astype(float).fillna(0).values
    cols = ["#bbbbbb" if v == "v2" else "#333333" for v in piv["versao"]]
    ax.bar(range(len(vals)), vals, color=cols, edgecolor="#111111")
    for i, v in enumerate(vals):
        ax.text(i, v + 0.01, f"{v:.2f}", ha="center", fontsize=8.5)
    ax.axhline(0.5, color="#444444", ls="--", lw=1)
    ax.set_xticks(range(len(vals))); ax.set_xticklabels(piv["rot"], fontsize=7)
    ax.set_ylim(0, 1.05); ax.set_ylabel("AUC leave-one-episode-out")
    ax.set_title("v2 (24 a 48 meses) x v3 (12 a 24 meses), recessoes domesticas", fontweight="bold")
    fig.tight_layout(); fig.savefig(GRAF / "02_comparacao_v2_v3.png", dpi=300); plt.close(fig)

    top = df_uni.dropna(subset=["auc_12_24_todos_meses"]).head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.barh(top["rotulo"], top["auc_12_24_todos_meses"], color="#333333", edgecolor="#111111")
    ax.axvline(0.5, color="#777777", ls="--", lw=1)
    for i, (v, e) in enumerate(zip(top["auc_12_24_todos_meses"], top["estavel_acima_acaso_nas_3_dobras"])):
        ax.text(v + 0.01, i, f"{v:.2f} ({'estavel' if e == 'sim' else 'instavel'})", va="center", fontsize=8.5)
    ax.set_xlim(0, 1.15)
    ax.set_title("Indicadores individuais — AUC no horizonte de 12 a 24 meses", fontweight="bold")
    fig.tight_layout(); fig.savefig(GRAF / "03_indicadores_12_24.png", dpi=300); plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 4.6))
    if "endividamento_familias" in panel:
        ax.plot(panel.index, panel["endividamento_familias"], color="#111111", lw=1.6, label="Endividamento das familias (% da renda)")
    if "comprometimento_renda_fam" in panel:
        ax.plot(panel.index, panel["comprometimento_renda_fam"], color="#777777", lw=1.4, ls="--", label="Comprometimento de renda (%)")
    shade(ax)
    ax.set_title("Endividamento e comprometimento de renda das familias", fontweight="bold")
    ax.legend(frameon=False, fontsize=8, loc="upper left"); ax.grid(True, axis="y")
    fig.tight_layout(); fig.savefig(GRAF / "04_endividamento_familias.png", dpi=300); plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.4))
    labs, vals, lims, hs = [], [], [], []
    for _, r in df_atual.iterrows():
        labs.append(r["horizonte"] + "\n" + {v: k for k, v in NOMES.items()}[r["modelo"]])
        vals.append(r["leitura_modelo_final"] or 0); lims.append(r["limiar"])
    ax.bar(range(len(vals)), vals, color=["#bbbbbb"] * 3 + ["#333333"] * 3, edgecolor="#111111")
    for i, (v, l) in enumerate(zip(vals, lims)):
        ax.plot([i - 0.4, i + 0.4], [l, l], color="#000000", lw=1.4)
        ax.text(i, v + 0.01, f"{v:.2f}", ha="center", fontsize=8.5)
    ax.set_xticks(range(len(vals))); ax.set_xticklabels(labs, fontsize=8)
    ax.set_ylim(0, 1)
    ax.set_title("Leitura de dezembro de 2026 e limiar de alerta de cada modelo", fontweight="bold")
    fig.tight_layout(); fig.savefig(GRAF / "05_leitura_atual.png", dpi=300); plt.close(fig)

    # ---------------- planilha: acrescenta abas v3 ao indicadores.xlsx da v2 ----------------
    src = V2 / "indicadores.xlsx"
    wb = openpyxl.load_workbook(src)
    for nm in list(wb.sheetnames):
        if nm.startswith("v3_"):
            del wb[nm]

    def add(name, df):
        ws = wb.create_sheet(title=name[:31])
        ws.append(list(df.columns))
        for c in range(1, len(df.columns) + 1):
            cell = ws.cell(row=1, column=c)
            cell.font = Font(bold=True, color="FFFFFF"); cell.fill = PatternFill("solid", fgColor="222222")
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        for row in df.itertuples(index=False):
            ws.append([None if (isinstance(v, float) and np.isnan(v)) else (v.item() if hasattr(v, "item") else v) for v in row])
        for col in ws.columns:
            ws.column_dimensions[col[0].column_letter].width = min(max(max(len(str(c.value or "")) for c in col) + 3, 12), 50)

    add("v3_Comparacao_v2_v3", df_comp)
    add("v3_Modelos_Mascaras", df_res)
    add("v3_Antecedencia", df_leads)
    add("v3_Indicadores_12_24", df_uni)
    add("v3_Familias_AUC", df_fam)
    add("v3_Familias_Trajetoria", df_traj)
    add("v3_Familias_Limiares", df_cruz)
    add("v3_Familias_Ablacao", df_abl)
    add("v3_Leitura_Atual", df_atual)
    wb.save(OUT / "indicadores.xlsx")
    shutil.copy2(OUT / "indicadores.xlsx", V3 / "indicadores.xlsx")

    print("[03v3] comparacao")
    print(df_comp.to_string())
    print("[03v3] antecedencia")
    print(df_leads.to_string())
    print("[03v3] indicadores")
    print(df_uni.head(12).to_string())
    print("[03v3] familias")
    print(df_fam.to_string())
    print(df_traj.to_string())
    print(df_cruz.to_string())
    print(df_abl.to_string())
    print(df_atual.to_string())


if __name__ == "__main__":
    main()
