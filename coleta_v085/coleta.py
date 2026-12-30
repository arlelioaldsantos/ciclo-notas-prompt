#!/usr/bin/env python3
"""Coleta completa de estudos guiada pela v085 (ART-23). Fases: busca -> deduplicacao -> triagem (2 modelos) -> selecao ->
texto completo aberto -> leitura dupla -> desempate (3o provedor) -> planilha. Retomavel por checkpoint. Somente IAs gratuitas.
Nao grava textos completos no repositorio e nao grava conclusoes: apenas metadados, extracoes e trechos conferidos."""
import json, os, re, sys, time, html, subprocess, threading, unicodedata, urllib.parse, urllib.request, collections, datetime
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
D = HERE / "dados"; D.mkdir(exist_ok=True)
TEXTOS = HERE / "textos"; TEXTOS.mkdir(exist_ok=True)   # nunca commitado
INI = time.time()
MAXM = float(os.environ.get("COLETA_MAX_MIN", "300"))
FIM = INI + MAXM * 60
ALVO = int(os.environ.get("COLETA_ALVO", "400"))
TESTE = int(os.environ.get("COLETA_TESTE", "0"))
GIT = os.environ.get("COLETA_GIT", "0") == "1"
BRANCH = os.environ.get("COLETA_BRANCH", "coleta-v085")
WORKERS = int(os.environ.get("COLETA_WORKERS", "10"))
LK = threading.RLock()

def log(m):
    with LK:
        print(time.strftime("%H:%M:%S"), m, flush=True)
        with open(D / "log.txt", "a") as f: f.write(time.strftime("%d/%m %H:%M:%S ") + str(m)[:500] + "\n")

def jl(p, default):
    p = Path(p)
    if p.exists():
        try: return json.loads(p.read_text(encoding="utf-8"))
        except Exception: return default
    return default
def js(p, obj):
    p = Path(p); tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8"); tmp.replace(p)

def norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    s = s.replace("\u00ad", "")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9%<>=]+", " ", s)).strip()

# ------------------------------------------------------------------ busca
import buscar_piloto as B
B.D = HERE
def core(q, n=25):
    u = "https://api.core.ac.uk/v3/search/works/?" + urllib.parse.urlencode({"q": q, "limit": n})
    d = json.loads(B.get(u)); out = []
    for w in d.get("results", []):
        doi = (w.get("doi") or "").lower()
        yr = w.get("yearPublished")
        dl = w.get("downloadUrl") or ""
        out.append(B.rec("CORE", w.get("title") or "", "; ".join(a.get("name", "") for a in (w.get("authors") or [])[:8]), yr if isinstance(yr, int) else None,
                         (w.get("publisher") or "") if isinstance(w.get("publisher"), str) else "", doi, dl or (("https://doi.org/" + doi) if doi else ""),
                         w.get("abstract") or "", dl, w.get("documentType") or ""))
    return out, d.get("totalHits")
B.FN["core"] = core

def fase_busca(ck):
    if ck.get("busca_ok"): return
    pck = jl(HERE / "busca_checkpoint.json", {"feitos": {}, "recs": [], "log": []})
    cck = jl(HERE / "busca_complemento.json", {"recs": [], "log": []})
    tarefas = []
    for bloco, idi, q, fontes in B.Q:
        for f in fontes.split(","): tarefas.append((f, bloco, idi, q))
    for bloco, idi, q, fontes in B.Q:   # CORE em todas as consultas em ingles
        if idi == "en": tarefas.append(("core", bloco, idi, q))
    for f, bloco, idi, q in [("openaire", "H_longo", "en", "early warning crisis"), ("openaire", "B6_recessao", "en", "leading indicators recession"),
            ("openaire", "B6_recessao", "pt", "indicadores antecedentes recessão"), ("openaire", "B5_cambio", "es", "indicadores adelantados crisis"),
            ("openaire", "B4_credito", "en", "credit boom financial crisis"), ("doaj", "H_longo", "en", "early warning crisis"),
            ("doaj", "B6_recessao", "en", "leading indicators recession"), ("doaj", "B6_recessao", "pt", "indicadores antecedentes"),
            ("doaj", "B4_credito", "es", "crisis bancarias"), ("worldbank", "H_longo", "en", "early warning crisis"), ("worldbank", "B4_credito", "en", "credit boom"),
            ("worldbank", "B6_recessao", "en", "recession forecasting"), ("cepal", "H_longo", "es", "alerta temprano crisis"), ("cepal", "B4_credito", "es", "crisis bancarias"),
            ("cepal", "B1_externo", "es", "vulnerabilidad externa"), ("scielo_oa", "B6_recessao", "pt", "recessão"),
            ("core", "H_longo", "en", "early warning crisis"), ("core", "B6_recessao", "en", "leading indicators recession")]:
        tarefas.append((f, bloco, idi, q))
    feitos = ck.setdefault("busca_feitos", {})
    seed = {(l["fonte"], l["consulta"]): l for l in pck["log"] + cck["log"]}
    seed_recs = collections.defaultdict(list)
    for r in pck["recs"] + cck["recs"]:
        seed_recs[(r.get("fonte_busca"), r.get("consulta"))].append(r)
    regs = ck.setdefault("registros", [])
    for f, bloco, idi, q in tarefas:
        key = f + " | " + q
        if key in feitos and not feitos[key].get("erro"): continue
        lab = B.LABEL.get(f, f)
        s = seed.get((f, q))
        if s and not s.get("erro") and f != "core":
            # reaproveita o resultado do piloto (mesma consulta, mesma fonte)
            novos = [r for r in pck["recs"] + cck["recs"] if r.get("consulta") == q and r.get("fonte_busca") == s.get("fonte_rotulo")]
            regs.extend(novos); feitos[key] = {"n": len(novos), "origem": "piloto", "fonte": f}
            continue
        err = None; recs = []; tot = None
        for att in range(3):
            try: recs, tot = B.FN[f](q); err = None; break
            except Exception as ex: err = str(ex)[:160]; time.sleep(6 * (att + 1))
        for r in recs:
            r["bloco_consulta"] = bloco; r["consulta"] = q; r["idioma_consulta"] = idi; r["fonte_busca"] = lab
        regs.extend(recs)
        feitos[key] = {"n": len(recs), "erro": err, "fonte": f, "total_na_base": tot}
        log(f"busca {f} | {q[:50]} | {len(recs)} {err or ''}")
        js(D / "estado.json", ck)
        time.sleep(3.0 if f == "core" else 1.2)
    if any(v.get("erro") for v in feitos.values()):
        log("busca com consultas em erro; serao repetidas na proxima execucao")
    else:
        ck["busca_ok"] = True
    js(D / "estado.json", ck)

# ------------------------------------------------------------------ dedupe
def ndoi(d):
    d = str(d or "").lower().strip(); d = re.sub(r"^https?://(dx\.)?doi\.org/", "", d)
    return d if d.startswith("10.") else ""

def fase_dedupe(ck):
    if ck.get("dedupe_ok"): return
    prev = jl(HERE / "anteriores_446.json", [])
    pd_doi = {ndoi(e.get("doi")) for e in prev if ndoi(e.get("doi"))}
    pd_tit = {norm(e["titulo"]) for e in prev if norm(e.get("titulo"))}
    uniq = {}
    for r in ck["registros"]:
        if not r.get("titulo") or len(norm(r["titulo"])) < 8: continue
        doi = ndoi(r.get("doi")); t = norm(r["titulo"])
        k = None
        if doi and ("d:" + doi) in uniq: k = "d:" + doi
        elif ("t:" + t) in uniq: k = "t:" + t
        if k:
            u = uniq[k]
            u["fontes_busca"].add(r.get("fonte_busca") or r.get("fonte")); u["blocos"].add(r.get("bloco_consulta"))
            if len(r.get("resumo") or "") > len(u["resumo"]): u["resumo"] = r["resumo"]
            if not u["oa_url"] and r.get("oa_url"): u["oa_url"] = r["oa_url"]
            if not u["doi"] and doi: u["doi"] = doi
            if doi: uniq["d:" + doi] = u
            continue
        u = {k2: r.get(k2) for k2 in ("fonte", "titulo", "autores", "ano", "veiculo", "url", "resumo", "oa_url", "tipo")}
        u["doi"] = doi; u["resumo"] = u["resumo"] or ""
        u["fontes_busca"] = {r.get("fonte_busca") or r.get("fonte")}; u["blocos"] = {r.get("bloco_consulta")}
        if doi: uniq["d:" + doi] = u
        uniq["t:" + t] = u
    U = sorted({id(v): v for v in uniq.values()}.values(), key=lambda u: norm(u["titulo"]))
    TEMA = r"recession|recess(a|ã)o|recesion|crisis|crises|crise|downturn|early warning|leading indicator|antecedente|alerta|financial cycle|ciclo financeiro|credit boom|sudden stop|parada|vulnerab|growth.at.risk|business cycle|ciclo de neg|debt distress|default soberano|sovereign"
    PREV = r"predict|forecast|previs|early warning|leading|anteced|adelant|alerta|probabilit|sinal|signal|determin|antecedent"
    LONGO = r"medium[- ]term|medi(o|um) prazo|mediano plazo|long[- ]horizon|longer horizon|two years|three years|four years|2 years|3 years|4 years|dois anos|tr(e|ê)s anos|dos a(n|ñ)os|tres a(n|ñ)os|24 months|36 months|48 months|24 meses|36 meses|48 meses|eight quarters|twelve quarters|financial cycle|ciclo financeiro|credit boom|growth.at.risk"
    novos = []
    for i, u in enumerate(U):
        t = norm(u["titulo"])
        u["ja_nos_446"] = bool((u["doi"] and u["doi"] in pd_doi) or t in pd_tit)
        txt = (u["titulo"] + " " + u["resumo"]).lower()
        u["tema_codigo"] = bool(re.search(TEMA, txt)) and bool(re.search(PREV, txt) or re.search(r"crisis|crise|recession|recess", u["titulo"].lower()))
        u["sinal_horizonte_longo"] = bool(re.search(LONGO, txt))
        u["prioridade_codigo"] = (2 if u["sinal_horizonte_longo"] else 0) + (1 if u["tema_codigo"] else 0) + (1 if u["resumo"] else 0) + (1 if u.get("oa_url") else 0) + (1 if "H_longo" in u["blocos"] else 0)
        u["fontes_busca"] = sorted(x for x in u["fontes_busca"] if x); u["blocos"] = sorted(x for x in u["blocos"] if x)
    novos = [u for u in U if not u["ja_nos_446"]]
    for i, u in enumerate(novos): u["id"] = "N%04d" % (i + 1)
    js(D / "candidatos.json", novos)
    ck["dedupe_ok"] = True
    ck["contagens_busca"] = {"registros_brutos": len(ck["registros"]), "unicos": len(U), "ja_nos_446": sum(u["ja_nos_446"] for u in U), "novos": len(novos),
                             "novos_com_resumo": sum(bool(u["resumo"]) for u in novos)}
    ck.pop("registros", None)
    js(D / "estado.json", ck)
    log("dedupe " + json.dumps(ck["contagens_busca"]))

# ------------------------------------------------------------------ JSON
def parse_json(t):
    t = re.sub(r"<think>.*?</think>", "", t or "", flags=re.S)
    i, j = t.find("{"), t.rfind("}")
    if i < 0 or j < 0: raise ValueError("sem JSON")
    return json.loads(t[i:j + 1])

HORIZ = ("sim", "parcial", "nao", "nao_informado")
def hnorm(x):
    x = str(x if x is not None else "nao_informado").strip().lower().replace("ã", "a").replace(" ", "_")
    return x if x in HORIZ else None
def bnorm(x):
    if isinstance(x, bool): return x
    s = str(x).strip().lower()
    if s in ("true", "sim", "yes"): return True
    if s in ("false", "nao", "não", "no"): return False
    return None

def val_triagem(ids):
    def v(t):
        d = parse_json(t)
        itens = d.get("itens") if isinstance(d, dict) else None
        if not isinstance(itens, list): raise ValueError("sem itens")
        out = {}
        for it in itens:
            if not isinstance(it, dict) or "id" not in it: continue
            p = bnorm(it.get("pertinente"))
            if p is None: continue
            out[str(it["id"])] = {"pertinente": p, "horizonte_longo": bnorm(it.get("horizonte_longo")) is True,
                                  "evento": str(it.get("evento") or "")[:40], "motivo": str(it.get("motivo") or "")[:200]}
        if len(out) < max(1, int(0.6 * len(ids))): raise ValueError("poucos itens validos")
        return out
    return v

EVENTOS = ("recessao", "crise_bancaria", "crise_cambial", "crise_soberana", "parada_subita", "crise_financeira", "outro")
def val_leitura(t):
    d = parse_json(t)
    if not isinstance(d, dict): raise ValueError("nao e objeto")
    for k in ("trata_do_tema", "serve_24_48m", "evento"):
        if k not in d or d[k] in (None, "", []): raise ValueError("falta " + k)
    if bnorm(d["trata_do_tema"]) is None: raise ValueError("trata_do_tema invalido")
    if hnorm(d["serve_24_48m"]) is None: raise ValueError("serve_24_48m invalido")
    ev = d["evento"]
    if isinstance(ev, dict):
        if not ev.get("valor"): raise ValueError("evento sem valor")
    elif not isinstance(ev, str): raise ValueError("evento invalido")
    return d

def val_arbitro(t):
    d = parse_json(t)
    if not isinstance(d, dict): raise ValueError("nao e objeto")
    for k in ("trata_do_tema", "serve_24_48m", "evento"):
        if k not in d or d[k] in (None, ""): raise ValueError("falta " + k)
    if hnorm(d["serve_24_48m"]) is None: raise ValueError("serve_24_48m invalido")
    return d

# ------------------------------------------------------------------ regra unica de horizonte (correcao 1)
DEF_HORIZONTE = (
 "DEFINICAO UNICA DE HORIZONTE E EVENTO (use exatamente esta):\n"
 "- O evento previsto precisa ser uma RECESSAO ou uma CRISE MACROFINANCEIRA (bancaria, cambial, soberana/divida, parada subita, crise financeira sistemica).\n"
 "- Queda de preco de ativos, estouro de bolha ou bust de PRECOS DE IMOVEIS, sozinhos, NAO sao esse evento: nesse caso evento = \"outro\" e serve_24_48m NUNCA pode ser \"sim\".\n"
 "- serve_24_48m = \"sim\" somente se o estudo testa explicitamente um horizonte de 24 a 48 meses (2 a 4 anos, 8 a 16 trimestres) entre o indicador e o inicio da recessao ou crise macrofinanceira.\n"
 "- serve_24_48m = \"parcial\" se o estudo usa janela acumulada que toca esse intervalo (ex.: \"nos proximos 3 anos\") ou fala em \"medio prazo\" sem numero, sempre para recessao ou crise macrofinanceira.\n"
 "- serve_24_48m = \"nao\" se testa apenas horizontes menores que 24 meses, ou se o evento previsto nao e recessao nem crise macrofinanceira.\n"
 "- serve_24_48m = \"nao_informado\" se o texto nao diz o horizonte.\n"
 "- Horizonte = distancia entre a disponibilidade do indicador e o inicio do evento. Nao confunda a janela de acumulo do indicador (ex.: crescimento do credito em 3 anos) com o horizonte de previsao.\n")

ATIVO = re.compile(r"housing|house price|housing price|home price|real estate price|property price|asset price|stock price|equity price|housing bust|house bust|housing bubble|price bust|co-?explosive|imobili|precio de la vivienda|preco.{0,12}imove", re.I)
MACRO = re.compile(r"recession|recess|gdp|output|banking cris|bank cris|currency cris|sovereign|sudden stop|financial cris|systemic cris|debt cris|crise|crisis|economic downturn|downturn", re.I)

def evento_valor(d):
    ev = d.get("evento")
    if isinstance(ev, dict): return str(ev.get("valor") or "").strip().lower(), str(ev.get("trecho") or "")
    return str(ev or "").strip().lower(), ""

def aplicar_regra(d):
    """Aplica por codigo a definicao unica. Marca ajustes; nunca transforma algo em sim."""
    ajustes = []
    d["trata_do_tema"] = bnorm(d.get("trata_do_tema"))
    d["serve_24_48m"] = hnorm(d.get("serve_24_48m")) or "nao_informado"
    ev, ev_tr = evento_valor(d)
    ev = ev.replace(" ", "_").replace("ã", "a").replace("ç", "c")
    if ev not in EVENTOS:
        ev2 = "outro"
        for e in EVENTOS[:-1]:
            if e.split("_")[-1][:5] in ev or e[:6] in ev: ev2 = e; break
        if "recess" in ev: ev2 = "recessao"
        ev = ev2
    jh = d.get("justificativa_horizonte") if isinstance(d.get("justificativa_horizonte"), dict) else {}
    de = d.get("definicao_evento") if isinstance(d.get("definicao_evento"), dict) else {}
    titulo = str(d.get("_titulo") or "")
    base = " ".join([ev_tr, str(de.get("valor") or ""), str(de.get("trecho") or ""), str(jh.get("trecho") or ""), str(jh.get("valor") or ""), str(d.get("trecho") or ""), str(d.get("motivo") or "")])
    alvo_macro = re.compile(r"recession|recess|gdp|output|banking cris|bank cris|currency cris|sovereign|sudden stop|financial cris|systemic cris|debt cris|crise|crisis|downturn|atividade|pib", re.I)
    if ev != "outro" and ATIVO.search(base + " " + titulo):
        alvo = " ".join([str(de.get("valor") or ""), str(jh.get("valor") or "")])
        bolha = re.compile(r"co-?explos|bubble|bolha|bust|housing boom", re.I)
        titulo_alvo_ativo = ATIVO.search(titulo) and not alvo_macro.search(ATIVO.sub(" ", titulo))
        if ATIVO.search(base) and not alvo_macro.search(ATIVO.sub(" ", alvo)):
            ev = "outro"; ajustes.append("evento reclassificado como outro: o evento previsto e preco de ativo/imovel")
        elif titulo_alvo_ativo and (bolha.search(base) or not alvo_macro.search(ATIVO.sub(" ", ev_tr))):
            ev = "outro"; ajustes.append("evento reclassificado como outro: estudo sobre bolha/preco de imovel, sem recessao ou crise como evento previsto")
            ev = "outro"; ajustes.append("evento reclassificado como outro: o evento previsto e preco de ativo/imovel")
    if isinstance(d.get("evento"), dict): d["evento"]["valor"] = ev
    else: d["evento"] = {"valor": ev, "trecho": ev_tr}
    d["evento_normalizado"] = ev
    titulo_ativo = re.search(r"housing|house price|real estate|imobili|vivienda|property market|asset price", titulo, re.I) and not re.search(r"recession|recess|crise|crisis", titulo, re.I)
    if ev != "outro" and titulo_ativo:
        citados = " ".join(str(o.get("trecho") or "") for o in (d.get("evento"), de, jh) if isinstance(o, dict))
        if not re.search(r"recession|recess|banking cris|bank cris|currency cris|sovereign|sudden stop|financial cris|systemic cris|debt cris|crise|crisis|downturn|gdp", citados, re.I):
            ev = "outro"; ajustes.append("evento reclassificado como outro: titulo sobre imoveis/ativos e nenhum trecho citado liga o horizonte a recessao ou crise")
    if isinstance(d.get("evento"), dict): d["evento"]["valor"] = ev
    else: d["evento"] = {"valor": ev, "trecho": ev_tr}
    if ev == "outro" and d["serve_24_48m"] in ("sim", "parcial"):
        d["serve_24_48m"] = "nao"; ajustes.append("serve_24_48m rebaixado: evento nao e recessao nem crise macrofinanceira")
    if d["trata_do_tema"] is False and d["serve_24_48m"] in ("sim", "parcial"):
        d["serve_24_48m"] = "nao"; ajustes.append("serve_24_48m rebaixado: nao trata do tema")
    d["ajustes_codigo"] = ajustes
    return d

def verificar_trechos(d, fonte):
    base = norm(fonte); n_ok = 0; n = 0
    def chk(o):
        nonlocal n_ok, n
        if not isinstance(o, dict) or not o.get("trecho"): return
        n += 1
        q = norm(o["trecho"]).strip()
        ok = len(q.split()) >= 4 and q in base
        if not ok and len(q.split()) >= 8:
            ok = q.replace(" ", "") in base.replace(" ", "") and len(q) > 30
            if ok: o["verificacao"] = "ok_sem_espacos"
        o["trecho_verificado"] = bool(ok)
        o["usar_como_evidencia"] = bool(ok)
        n_ok += bool(ok)
    for k in ("pais_amostra", "periodo_amostra", "evento", "definicao_evento", "metodo", "desempenho", "fora_da_amostra", "justificativa_horizonte"):
        chk(d.get(k))
    if "trecho" in d: chk(d)
    inds = d.get("indicadores") if isinstance(d.get("indicadores"), list) else []
    d["indicadores"] = [x for x in inds if isinstance(x, dict)]
    for x in d["indicadores"]: chk(x)
    d["_trechos"] = n; d["_trechos_ok"] = n_ok
    return d
