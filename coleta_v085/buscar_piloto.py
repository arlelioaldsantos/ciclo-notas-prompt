#!/usr/bin/env python3
"""Piloto ART-23: busca de estudos guiada pela v085, com enfase em antecedencia de 24 a 48 meses.
Fontes publicas gratuitas, sem chave. Salva checkpoint por consulta em busca_checkpoint.json."""
import json, re, time, html, urllib.parse, urllib.request, unicodedata, sys
from pathlib import Path
D = Path(__file__).resolve().parent
CK = D / "busca_checkpoint.json"
UA = {"User-Agent": "Mozilla/5.0 (piloto-pesquisa-academica/1.0; metadata only)"}
T0 = time.time()

def get(url, timeout=45, data=None, headers=None):
    h = dict(UA); h.update(headers or {})
    req = urllib.request.Request(url, headers=h, data=data)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")

def strip(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()

def inv_abs(inv):
    if not inv: return ""
    return " ".join(w for _, w in sorted((p, w) for w, ps in inv.items() for p in ps))

# ---------- consultas derivadas da v085 (secao 6), com termos de horizonte longo ----------
# (bloco, idioma, consulta, fontes)
Q = [
 ("H_longo", "en", "early warning indicators financial crisis two to three years ahead", "openalex,crossref,openaire,nber"),
 ("H_longo", "en", "predicting recessions medium-term horizon 8 to 12 quarters", "openalex,crossref,nber"),
 ("H_longo", "en", "financial cycle medium-term recession risk credit boom", "openalex,crossref,openaire"),
 ("H_longo", "en", "credit-to-GDP gap early warning medium term horizon emerging markets", "openalex,bis,worldbank"),
 ("H_longo", "en", "household debt medium-run growth predictability three years", "openalex,nber,crossref"),
 ("H_longo", "en", "growth at risk medium term financial vulnerabilities emerging markets", "openalex,imf_oa,worldbank"),
 ("H_longo", "en", "debt service ratio early warning crises medium-term", "openalex,bis"),
 ("H_longo", "pt", "indicadores antecedentes recessão horizonte de dois a quatro anos", "openalex,openaire,scielo_oa,fgv_oa,ipea"),
 ("H_longo", "pt", "ciclo financeiro previsão de crises médio prazo Brasil", "openalex,scielo_oa,bcb_oa,ipea"),
 ("H_longo", "es", "indicadores de alerta temprano crisis horizonte de mediano plazo", "openalex,cepal,openaire"),
 ("B4_credito", "en", "credit boom bust predicting banking crises emerging markets", "openalex,crossref,bis"),
 ("B4_credito", "es", "boom de crédito crisis bancarias economías emergentes alerta temprano", "openalex,cepal"),
 ("B2_fiscal", "en", "sovereign debt distress prediction medium term emerging markets", "openalex,imf_oa,worldbank"),
 ("B2_fiscal", "pt", "sustentabilidade da dívida pública Brasil risco fiscal", "openalex,ipea,bcb_oa"),
 ("B1_externo", "en", "sudden stops external vulnerability early warning Latin America", "openalex,imf_oa,cepal"),
 ("B3_juros", "en", "term spread predicting recessions emerging economies", "openalex,nber,crossref"),
 ("B5_cambio", "en", "currency crisis early warning signals emerging markets out-of-sample", "openalex,crossref,bis"),
 ("B6_recessao", "pt", "previsão de recessão indicadores antecedentes Brasil", "openalex,scielo_oa,bcb_oa,fgv_oa"),
 ("B6_recessao", "en", "recession forecasting leading indicators Brazil Latin America", "openalex,nber,worldbank"),
 ("B10_politica", "en", "political instability economic crises prediction emerging markets", "openalex,crossref"),
 ("B10_politica", "pt", "incerteza política atividade econômica Brasil indicador antecedente", "openalex,fgv_oa,ipea"),
 ("B7_empresas_familias", "en", "corporate leverage zombie firms financial fragility crisis prediction", "openalex,bis"),
 ("B7_empresas_familias", "es", "endeudamiento de los hogares servicio de la deuda crisis", "openalex,cepal"),
 ("B8_commodities", "en", "terms of trade commodity prices crises emerging markets leading", "openalex,imf_oa"),
 ("B9_ativos", "en", "house prices asset price booms predicting recessions", "openalex,bis,nber"),
 ("B0_metodos", "en", "early warning system crisis evaluation out-of-sample false alarms", "openalex,crossref,doaj"),
 ("B0_metodos", "en", "machine learning recession prediction long horizon", "openalex,doaj"),
 ("Brasil_comparaveis", "pt", "recessão brasileira 2014-2016 determinantes antecedentes", "openalex,scielo_oa,ipea,bcb_oa"),
 ("Brasil_comparaveis", "es", "crisis latinoamericanas vulnerabilidad externa recesión", "openalex,cepal"),
 ("nao_crise", "en", "early warning crisis prediction false alarms tranquil periods", "openalex,nber"),
]

OA_SRC = {"imf_oa": "S4210171147", "scielo_oa": None, "fgv_oa": "S7407161476", "bcb_oa": None}

def rec(fonte, titulo, autores="", ano=None, veiculo="", doi="", url="", resumo="", oa_url="", tipo=""):
    return {"fonte": fonte, "titulo": strip(titulo), "autores": autores, "ano": ano, "veiculo": veiculo,
            "doi": (doi or "").lower().replace("https://doi.org/", ""), "url": url, "resumo": strip(resumo)[:3000],
            "oa_url": oa_url or "", "tipo": tipo}

def openalex(q, src=None, scielo=False, bcb=False, n=25):
    p = {"search": q, "per-page": n}
    f = []
    if src: f.append("primary_location.source.id:" + src)
    if scielo: f.append("indexed_in:scielo")
    if bcb: f.append("raw_affiliation_strings.search:Banco Central do Brasil")
    if f: p["filter"] = ",".join(f)
    d = json.loads(get("https://api.openalex.org/works?" + urllib.parse.urlencode(p)))
    out = []
    for w in d.get("results", []):
        au = "; ".join((a.get("author") or {}).get("display_name", "") for a in w.get("authorships", [])[:8])
        loc = w.get("primary_location") or {}
        src_ = (loc.get("source") or {}).get("display_name", "")
        oa = w.get("best_oa_location") or {}
        oa_url = oa.get("pdf_url") or oa.get("landing_page_url") or ""
        out.append(rec("OpenAlex", w.get("title") or "", au, w.get("publication_year"), src_, w.get("doi") or "",
                       w.get("doi") or w.get("id"), inv_abs(w.get("abstract_inverted_index")), oa_url, w.get("type") or ""))
    return out, d.get("meta", {}).get("count")

def crossref(q, n=25):
    u = "https://api.crossref.org/works?" + urllib.parse.urlencode({"query.bibliographic": q, "rows": n, "select": "DOI,title,author,issued,container-title,abstract,URL,type"})
    d = json.loads(get(u)); out = []
    for it in d["message"]["items"]:
        t = (it.get("title") or [""])[0]
        if not t: continue
        au = "; ".join((" ".join(filter(None, [a.get("given"), a.get("family")])) or a.get("name", "")) for a in it.get("author", [])[:8])
        try: yr = it["issued"]["date-parts"][0][0]
        except Exception: yr = None
        out.append(rec("Crossref", t, au, yr, (it.get("container-title") or [""])[0], it.get("DOI", ""), it.get("URL", ""), it.get("abstract", ""), "", it.get("type", "")))
    return out, d["message"].get("total-results")

def aslist(x): return [] if x is None else (x if isinstance(x, list) else [x])

def openaire(q, n=25):
    u = "https://api.openaire.eu/search/publications?" + urllib.parse.urlencode({"keywords": q, "format": "json", "size": n})
    d = json.loads(get(u)); res = d.get("response", {}).get("results") or {}; out = []
    for r in aslist(res.get("result")):
        try: e = r["metadata"]["oaf:entity"]["oaf:result"]
        except Exception: continue
        titles = aslist(e.get("title")); t = ""
        for tt in titles:
            if isinstance(tt, dict) and tt.get("@classid") == "main title": t = tt.get("$", ""); break
        if not t and titles and isinstance(titles[0], dict): t = titles[0].get("$", "")
        if not t: continue
        au = "; ".join(c.get("$", "") for c in aslist(e.get("creator"))[:8] if isinstance(c, dict))
        yr = (e.get("dateofacceptance") or {}).get("$", "")[:4] if isinstance(e.get("dateofacceptance"), dict) else ""
        doi = ""; url = ""
        for pid in aslist(e.get("pid")):
            if isinstance(pid, dict) and pid.get("@classid") == "doi": doi = str(pid.get("$", "")).lower()
        for ch in aslist(e.get("children", {}).get("instance") if isinstance(e.get("children"), dict) else None):
            if isinstance(ch, dict):
                for wr in aslist(ch.get("webresource")):
                    if isinstance(wr, dict) and wr.get("url"):
                        url = wr["url"] if isinstance(wr["url"], str) else (wr["url"].get("$", "") if isinstance(wr["url"], dict) else ""); break
        desc = e.get("description")
        desc = " ".join(str(x.get("$", "")) for x in aslist(desc) if isinstance(x, dict))
        jr = e.get("journal"); veic = jr.get("@name", "") if isinstance(jr, dict) else ""
        out.append(rec("OpenAIRE", t, au, int(yr) if yr.isdigit() else None, veic, doi, url or (("https://doi.org/" + doi) if doi else ""), desc))
    tot = ((d.get("response") or {}).get("header") or {}).get("total", {})
    return out, tot.get("$") if isinstance(tot, dict) else tot

def nber(q, n=25):
    u = "https://www.nber.org/api/v1/working_page_listing/contentType/working_paper/_/_/search?" + urllib.parse.urlencode({"q": q, "page": 1, "perPage": n})
    d = json.loads(get(u)); out = []
    for it in d.get("results", []):
        m = re.search(r"/papers/(w\d+)", it.get("url", ""))
        mm = re.search(r"(19|20)\d\d", it.get("displaydate") or "")
        wp = m.group(1) if m else ""
        out.append(rec("NBER", it.get("title", ""), "; ".join(strip(a) for a in it.get("authors", [])), int(mm.group(0)) if mm else None,
                       "NBER Working Paper " + wp, ("10.3386/" + wp) if wp else "", "https://www.nber.org" + it.get("url", ""), it.get("abstract", ""),
                       ("https://www.nber.org/system/files/working_papers/%s/%s.pdf" % (wp, wp)) if wp else "", "working_paper"))
    return out, d.get("totalResults")

def worldbank(q, n=25):
    u = "https://search.worldbank.org/api/v2/wds?" + urllib.parse.urlencode({"format": "json", "qterm": q, "rows": n, "fl": "display_title,docdt,pdfurl,url,abstracts,docty,authors"})
    d = json.loads(get(u)); out = []
    docs = d.get("documents", {})
    for k, v in (docs.items() if isinstance(docs, dict) else []):
        if k == "facets" or not isinstance(v, dict): continue
        t = v.get("display_title") or ""
        if not t: continue
        ab = v.get("abstracts") or {}
        ab = ab.get("cdata!", "") if isinstance(ab, dict) else str(ab)
        yr = (v.get("docdt") or "")[:4]
        au = v.get("authors") or {}
        au = "; ".join(a.get("author", "") for a in au.values() if isinstance(a, dict)) if isinstance(au, dict) else ""
        out.append(rec("Banco Mundial", t, au, int(yr) if yr.isdigit() else None, "World Bank " + str(v.get("docty", "")), "", v.get("url", ""), ab, v.get("pdfurl", ""), str(v.get("docty", ""))))
    return out, d.get("total")

def dspace(base, fonte):
    def f(q, n=25):
        u = base + "/server/api/discover/search/objects?" + urllib.parse.urlencode({"query": q, "size": n})
        d = json.loads(get(u)); sr = d["_embedded"]["searchResult"]; out = []
        for o in sr["_embedded"]["objects"]:
            it = o["_embedded"]["indexableObject"]; md = it.get("metadata", {})
            g = lambda k: "; ".join(x["value"] for x in md.get(k, []))
            t = it.get("name") or g("dc.title")
            yr = (g("dc.date.issued") or "")[:4]
            handle = it.get("handle")
            url = base + "/handle/" + handle if handle else ""
            out.append(rec(fonte, t, g("dc.contributor.author"), int(yr) if yr.isdigit() else None, g("dc.publisher") or fonte, g("dc.identifier.doi"), url,
                           g("dc.description.abstract"), url, g("dc.type")))
        return out, sr.get("page", {}).get("totalElements")
    return f

def doaj(q, n=25):
    u = "https://doaj.org/api/search/articles/" + urllib.parse.quote(q) + "?" + urllib.parse.urlencode({"pageSize": n})
    d = json.loads(get(u)); out = []
    for r in d.get("results", []):
        b = r.get("bibjson", {})
        doi = next((i["id"] for i in b.get("identifier", []) if i.get("type") == "doi"), "")
        url = next((l["url"] for l in b.get("link", []) if l.get("url")), "")
        yr = str(b.get("year", ""))
        out.append(rec("DOAJ", b.get("title", ""), "; ".join(a.get("name", "") for a in b.get("author", [])[:8]), int(yr) if yr.isdigit() else None,
                       (b.get("journal") or {}).get("title", ""), doi, url, b.get("abstract", ""), url, "article"))
    return out, d.get("total")

_BIS = None
def bis(q, n=25):
    """BIS: feed RSS dos working papers (lista recente) + busca textual local; sem API de busca aberta."""
    global _BIS
    if _BIS is None:
        x = get("https://www.bis.org/doclist/wppubls.rss"); _BIS = []
        for m in re.finditer(r"<item rdf:about=\"([^\"]+)\">(.*?)</item>", x, re.S):
            b = m.group(2)
            t = re.search(r"<title>(.*?)</title>", b, re.S); ds = re.search(r"<description>(.*?)</description>", b, re.S)
            dt = re.search(r"<dc:date>(.*?)</dc:date>", b)
            _BIS.append((m.group(1), strip(t.group(1)) if t else "", strip(ds.group(1)) if ds else "", (dt.group(1)[:4] if dt else "")))
    terms = [w for w in re.findall(r"[a-z\-]{4,}", q.lower()) if w not in ("with", "from", "term", "markets", "emerging", "horizon", "medium")]
    sc = []
    for url, t, ds, yr in _BIS:
        txt = (t + " " + ds).lower(); s = sum(txt.count(w) for w in terms)
        if s: sc.append((s, url, t, ds, yr))
    sc.sort(key=lambda z: -z[0])
    out = [rec("BIS", t, "", int(yr) if yr.isdigit() else None, "BIS Working Papers", "", url, ds, url, "working_paper") for s, url, t, ds, yr in sc[:n]]
    return out, len(_BIS)

FN = {"openalex": lambda q: openalex(q), "crossref": crossref, "openaire": openaire, "nber": nber, "worldbank": worldbank,
      "cepal": dspace("https://repositorio.cepal.org", "CEPAL"), "ipea": dspace("https://repositorio.ipea.gov.br", "IPEA"),
      "doaj": doaj, "bis": bis,
      "imf_oa": lambda q: openalex(q, src=OA_SRC["imf_oa"]), "scielo_oa": lambda q: openalex(q, scielo=True),
      "fgv_oa": lambda q: openalex(q, src=OA_SRC["fgv_oa"]), "bcb_oa": lambda q: openalex(q, bcb=True)}
LABEL = {"imf_oa": "FMI (via OpenAlex, IMF Working Paper)", "scielo_oa": "SciELO (via OpenAlex, indexed_in:scielo)",
         "fgv_oa": "FGV (via OpenAlex, FGV Repositório Digital)", "bcb_oa": "BCB (via OpenAlex, afiliação Banco Central do Brasil)"}

def main():
    ck = json.loads(CK.read_text()) if CK.exists() else {"feitos": {}, "recs": [], "log": []}
    for bloco, idi, q, fontes in Q:
        for f in fontes.split(","):
            key = f + " | " + q
            if key in ck["feitos"]: continue
            t = time.time(); err = None; recs = []; tot = None
            for att in range(3):
                try:
                    recs, tot = FN[f](q); err = None; break
                except Exception as ex:
                    err = str(ex)[:160]; time.sleep(4 * (att + 1))
            for r in recs:
                r["bloco_consulta"] = bloco; r["consulta"] = q; r["idioma_consulta"] = idi; r["fonte_busca"] = LABEL.get(f, f)
            ck["recs"].extend(recs)
            ck["log"].append({"bloco": bloco, "idioma": idi, "consulta": q, "fonte": f, "fonte_rotulo": LABEL.get(f, f), "retornados": len(recs),
                              "total_na_base": tot, "erro": err, "segundos": round(time.time() - t, 1)})
            ck["feitos"][key] = 1
            CK.write_text(json.dumps(ck, ensure_ascii=False))
            print(f, "|", q[:50], "|", len(recs), err or "", flush=True)
            time.sleep(1.2)
    print("FIM", len(ck["recs"]), "registros", round(time.time() - T0), "s")

if __name__ == "__main__":
    main()
