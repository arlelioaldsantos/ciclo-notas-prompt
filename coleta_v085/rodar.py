#!/usr/bin/env python3
import json, sys, time
import coleta as C
import fases as F
from coleta import D, log, jl, js

def main():
    ck = jl(D / "estado.json", {})
    ck["execucoes"] = ck.get("execucoes", 0) + 1
    # reaplica a regra unica de horizonte a leituras ja gravadas (idempotente)
    cand_t = {u["id"]: u["titulo"] for u in jl(D / "candidatos.json", [])}
    for sid, e in F.ext.items():
        for pp in "ABC":
            d = (e.get(pp) or {}).get("dados")
            if d:
                d["_titulo"] = cand_t.get(sid, d.get("_titulo", "")); C.aplicar_regra(d)
    F.js(F.EXT, F.ext)
    if ck.get("concluido"):
        log("ja concluido"); F.checkpoint(ck, "concluido"); return 0
    ck["fase"] = "busca"; C.fase_busca(ck)
    ck["fase"] = "dedupe"; C.fase_dedupe(ck)
    cand = jl(D / "candidatos.json", [])
    ck["fase"] = "triagem"; F.fase_triagem(ck, cand)
    sel = F.fase_selecao(ck, cand)
    ck["fase"] = "textos"; F.fase_textos(sel)
    cand_by = {u["id"]: u for u in cand}
    ck["fase"] = "leitura"; F.fase_leitura(ck, sel, cand_by)
    ck["fase"] = "desempate"; F.fase_desempate(ck, sel, cand_by)
    ids = [s["id"] for s in sel]
    faltam_tri = 0 if C.TESTE else sum(1 for u in cand if not all(isinstance((F.tri.get(u["id"], {}).get(p) or {}).get("pertinente"), bool) for p in ("T1", "T2")))
    faltam_lei = sum(1 for i in ids for p in "AB" if not (F.ext.get(i, {}).get(p) or {}).get("dados"))
    faltam_des = 0
    for i in ids:
        e = F.ext.get(i, {}); a, b = (e.get("A") or {}).get("dados"), (e.get("B") or {}).get("dados")
        if a and b and not (e.get("C") or {}).get("dados") and (a.get("serve_24_48m") != b.get("serve_24_48m") or a.get("trata_do_tema") != b.get("trata_do_tema") or a.get("evento_normalizado") != b.get("evento_normalizado")):
            faltam_des += 1
    ck["pendencias"] = {"triagem": faltam_tri, "leituras": faltam_lei, "desempates": faltam_des}
    if not any(ck["pendencias"].values()):
        ck["concluido"] = True; ck["fase"] = "concluido"
    else:
        ck["fase"] = "parcial"
    log("pendencias " + json.dumps(ck["pendencias"]))
    F.checkpoint(ck, ck["fase"])
    return 0

if __name__ == "__main__":
    sys.exit(main())
