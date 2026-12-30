#!/usr/bin/env python3
import json, sys, time
import fase2 as Z
from fase2 import ck, log

def pendencias():
    T = Z.todos()
    p = {}
    p["busca"] = 0 if ck.get("busca_ok") else 1
    p["triagem_novos"] = 0 if Z.TESTE else sum(1 for u in Z.NOVOS if Z.classe(u) == "sem_triagem")
    p["catalogo"] = 0 if Z.TESTE else sum(1 for u in T.values() if Z.no_catalogo(u) and Z.CAT.get(u["id"], {}).get("modelo_causas") is None)
    p["selecao"] = 0 if Z.SEL2.get("fechada") else 1
    ids = Z.SEL2.get("ids", [])
    p["leituras"] = sum(1 for i in ids for q in "AB" if not (Z.LEIT.get(i, {}).get(q) or {}).get("dados"))
    fl, fmin = Z.fronteira_pendencias()
    p["fronteira"] = fmin   # basta 5 leitores de fronteira por estudo; tenta chegar a 6
    por = Z.coletar_anotacoes()
    p["conexoes"] = 0
    if por and not p["leituras"] and not fmin:
        grupos = set()
        for c in Z.CAUSAS:
            if sum(1 for s in por if c in (Z.CAT.get(s, {}).get("causas") or [])) >= 2: grupos.add("causa:" + c)
        t = sorted(por)
        for k in range(0, len(t), 12):
            if len(t[k:k + 12]) >= 3: grupos.add("cruzado:%02d" % (k // 12))
        if Z.TESTE: grupos = set(sorted(grupos)[:2])
        p["conexoes"] = len(grupos - set(Z.IDEIAS))
    return p

def main():
    ck["execucoes"] = ck.get("execucoes", 0) + 1
    if ck.get("concluido"):
        log("fase2 ja concluida"); Z.checkpoint("concluido"); return 0
    Z.fase_busca()
    Z.fase_triagem()
    Z.fase_catalogo()
    Z.fase_selecao()
    if Z.SEL2.get("fechada"):
        Z.fase_textos()
        Z.fase_leitura()
    leit_pend = sum(1 for i in Z.SEL2.get("ids", []) for q in "AB" if not (Z.LEIT.get(i, {}).get(q) or {}).get("dados"))
    feitas_front_inicio = Z.contagens()["leituras_fronteira_feitas"]
    if Z.SEL2.get("fechada") and (leit_pend == 0 or not Z.tempo_ok() or Z.TESTE):
        # fronteira: estudos-chave da fase 1 ja podem ser relidos mesmo antes das leituras novas terminarem
        if Z.CAT: Z.fase_fronteira()
    p = pendencias()
    # conexoes: quando as leituras novas acabaram e a fronteira chegou ao minimo, ou quando a fronteira nao pode mais avancar nesta execucao
    fronteira_travada = p["fronteira"] > 0 and feitas_front_inicio is not None and Z.contagens()["leituras_fronteira_feitas"] == feitas_front_inicio
    if p["leituras"] == 0 and (p["fronteira"] == 0 or fronteira_travada) and Z.SEL2.get("fechada"):
        Z.fase_conexoes()
        p = pendencias()
    ck["pendencias"] = p
    ck["aguardando_cotas"] = False
    if not any(p.values()):
        ck["concluido"] = True; ck["fase"] = "concluido"
    else:
        ck["fase"] = "parcial"
        # se so falta fronteira/conexoes e nao ha provedor de fronteira disponivel, espera a volta das cotas
        resto = time.time()
        if not Z.front_disponiveis() and not any(p[k] for k in ("busca", "triagem_novos", "catalogo", "selecao", "leituras")):
            ck["aguardando_cotas"] = True
            fim_espera = min(Z.INI + 325 * 60, time.time() + Z.ESPERA_MAX_MIN * 60)
            log("aguardando cotas de fronteira; dormindo ate " + time.strftime("%H:%M", time.localtime(fim_espera)))
            while time.time() < fim_espera and not Z.front_disponiveis():
                time.sleep(60)
            if Z.front_disponiveis() and Z.tempo_ok():
                Z.fase_fronteira(); Z.fase_conexoes(); p = pendencias(); ck["pendencias"] = p
                if not any(p.values()): ck["concluido"] = True; ck["fase"] = "concluido"
    log("pendencias " + json.dumps(p))
    Z.checkpoint(ck["fase"])
    return 0

if __name__ == "__main__":
    sys.exit(main())
