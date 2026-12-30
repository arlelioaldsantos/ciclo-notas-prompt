#!/usr/bin/env python3
"""Texto completo SOMENTE em acesso aberto legal (OpenAlex locais OA, Unpaywall, link OA da propria fonte). Sem contorno de paywall.
Os textos ficam em textos/, que nunca e commitado."""
import json, re, subprocess, urllib.parse, urllib.request
from pathlib import Path
HERE = Path(__file__).resolve().parent
T = HERE / "textos"; T.mkdir(exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) pesquisa-academica/1.0"}
EMAIL = "research@example.org"

def get(u, timeout=45, raw=False):
    u = urllib.parse.quote(u, safe=":/?&=%+#,;@!$'()*")
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=timeout) as r:
        b = r.read(); ct = r.headers.get("Content-Type", ""); fu = r.geturl()
    return (b, ct, fu) if raw else json.loads(b.decode("utf-8", "replace"))

def oa_candidates(u):
    c = []; doi = u.get("doi") or ""
    try:
        w = None
        if doi: w = get("https://api.openalex.org/works/doi:" + urllib.parse.quote(doi))
        elif "openalex.org/W" in (u.get("url") or ""): w = get("https://api.openalex.org/works/" + u["url"].rsplit("/", 1)[-1])
        else:
            res = get("https://api.openalex.org/works?" + urllib.parse.urlencode({"search": u["titulo"][:200], "per-page": 3})).get("results", [])
            w = next((x for x in res if re.sub(r"\W+", "", (x.get("title") or "").lower()) == re.sub(r"\W+", "", u["titulo"].lower())), None)
        if w:
            u["oa_status"] = (w.get("open_access") or {}).get("oa_status")
            if not doi and w.get("doi"): doi = w["doi"].replace("https://doi.org/", ""); u["doi"] = doi
            for l in [w.get("best_oa_location")] + list(w.get("locations") or []):
                if l and l.get("is_oa"):
                    for k in ("pdf_url", "landing_page_url"):
                        if l.get(k): c.append(l[k])
    except Exception:
        pass
    if doi:
        try:
            up = get("https://api.unpaywall.org/v2/" + urllib.parse.quote(doi) + "?email=" + EMAIL)
            for l in [up.get("best_oa_location")] + list(up.get("oa_locations") or []):
                if l:
                    for k in ("url_for_pdf", "url"):
                        if l.get(k): c.append(l[k])
        except Exception:
            pass
    if u.get("oa_url"): c.append(u["oa_url"])
    out = []
    for x in c:
        if x and x not in out: out.append(x)
    return out

def dspace_pdf(url, handle):
    m = re.match(r"(https?://[^/]+)/", url)
    if not m: return []
    try:
        it = get(m.group(1) + "/server/api/pid/find?id=hdl:" + handle)
        bs = get(it["_links"]["bundles"]["href"])["_embedded"]["bundles"]
        out = []
        for b in bs:
            if b.get("name") == "ORIGINAL":
                for x in get(b["_links"]["bitstreams"]["href"])["_embedded"]["bitstreams"]:
                    if x.get("name", "").lower().endswith(".pdf"): out.append(x["_links"]["content"]["href"])
        return out
    except Exception:
        return []

def html_text(b):
    s = b.decode("utf-8", "replace")
    s = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", s)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s))
import html

def pdf_text(b):
    p = T / ("tmp_%d.pdf" % threading.get_ident()); p.write_bytes(b)
    txt = subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, timeout=120).stdout.decode("utf-8", "replace")
    try: p.unlink()
    except Exception: pass
    return re.sub(r"[ \t]+", " ", txt)
import threading

def fetch_text(url, depth=0):
    mh = re.match(r"https?://[^/]+/(?:.*/)?handle/(.+)$", url)
    if mh and depth == 0:
        for p in dspace_pdf(url, mh.group(1)):
            t, kind = fetch_text(p, 1)
            if t: return t, kind
    b, ct, fu = get(url, timeout=60, raw=True)
    if len(b) > 60_000_000: return "", "grande"
    if b[:4] == b"%PDF" or "pdf" in ct.lower():
        return pdf_text(b), "pdf"
    t = html_text(b)
    if len(t) < 15000 and depth == 0:
        m = re.search(rb'href="([^"]+\.pdf[^"]*)"', b)
        if m:
            pu = urllib.parse.urljoin(fu, m.group(1).decode())
            try:
                t2, k2 = fetch_text(pu, 1)
                if t2: return t2, k2
            except Exception: pass
        return "", "html_curto"
    return t, "html"

def obter(u):
    """Devolve dict com texto_completo bool; grava textos/<id>.txt se achou."""
    dest = T / (u["id"] + ".txt")
    if dest.exists(): return {"texto_completo": True, "chars": dest.stat().st_size, "cache": True}
    info = {"texto_completo": False, "tentativas": 0}
    try: cands = oa_candidates(u)
    except Exception: cands = []
    info["candidatos_oa"] = len(cands)
    for url in cands[:6]:
        info["tentativas"] += 1
        try:
            t, kind = fetch_text(url)
            if len(t) >= 12000:
                dest.write_text(t, encoding="utf-8")
                info.update({"texto_completo": True, "url_texto": url, "tipo": kind, "chars": len(t)}); break
        except Exception as e:
            info["erro"] = str(e)[:80]
    info["oa_status"] = u.get("oa_status")
    return info
