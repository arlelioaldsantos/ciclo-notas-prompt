#!/usr/bin/env python3
"""Avaliacao por area do prompt_coleta com TODOS os modelos do free_pool (US$ 0).
Nao altera free_pool.py: apenas ajusta timeouts em memoria (240 s por chamada).
Retomavel: cada resposta e gravada em disco na hora; ao reiniciar, pula quem ja tem avaliacao valida.
Uso: python3 avaliar_resiliente.py <rodada> <arquivo_prompt> [--rapidos]
Para em 24/12/2026 23:00 (horario de Brasilia).
"""
import os, json, sys, re, time, threading, datetime, inspect
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
import free_pool

BASE = Path(os.environ.get('CICLO_ROOT') or Path(__file__).resolve().parent) / 'avaliacao'
CALL_TIMEOUT = 240
MAX_ATTEMPTS = 5
STOP_AT = datetime.datetime(2026, 12, 24, 23, 0).timestamp()
SERIAL = {"unorouter", "bazaarlink", "requesty", "regolo", "sealion", "vaaya", "aethercomputee",
          "kiosapi", "tokenharbor", "plugsky", "orcarouter", "synap", "llmkiwi", "cheapllm", "inferaft", "typhoon"}
CONC = {"gemini": 3, "groq": 3, "nvidia": 3, "cloudflare": 2, "aihorde": 2, "mistral": 2, "meganova": 2,
        "kilo": 2, "openrouter": 1, "cohere": 2, "zai": 1}

free_pool.SOCKET_TIMEOUT = CALL_TIMEOUT
free_pool.AIHORDE_JOB_TIMEOUT = float(CALL_TIMEOUT)
_orig_http = free_pool._http_json
def _http_long(url, data, headers, timeout=CALL_TIMEOUT):
    return _orig_http(url, data, headers, timeout=max(int(timeout or 0), CALL_TIMEOUT))
free_pool._http_json = _http_long
_orig_oai = free_pool._call_openai_compat
_sig = inspect.signature(_orig_oai)
def _oai_long(*a, **kw):
    b = _sig.bind_partial(*a, **kw)
    t = b.arguments.get("timeout")
    b.arguments["timeout"] = max(int(t or 0), CALL_TIMEOUT)
    return _orig_oai(*b.args, **b.kwargs)
free_pool._call_openai_compat = _oai_long

AREAS = [
 ("A1", "definicao do evento e dos horizontes 24-48 meses"),
 ("A2", "macro e ciclos"),
 ("A3", "monetaria, credito e financeiro"),
 ("A4", "fiscal e divida"),
 ("A5", "externo, cambio e commodities"),
 ("A6", "empresas, familias e emprego"),
 ("A7", "politica e instituicoes"),
 ("A8", "econometria e validacao"),
 ("A9", "estrategia de busca e cobertura de 200+ estudos"),
 ("A10", "integridade das fontes e clareza de execucao"),
]

RUBRICA = """Você é um avaliador rigoroso e independente, especialista em macroeconomia, crises financeiras, econometria de previsão e revisão sistemática.
Leia o TEXTO INTEGRAL abaixo, do começo ao fim. É um prompt de pesquisa destinado a IAs de pesquisa com busca real, para coletar estudos sobre indicadores antecedentes de grande recessão ou colapso com 24 a 48 meses de antecedência em economia parecida com a brasileira.
Avalie o texto em cada uma das 10 áreas abaixo, com nota de 0 a 10 com uma casa decimal, e aponte o principal defeito de cada área (ou "nenhum relevante"). Use toda a escala; justifique notas altas e baixas pelo conteúdo.
A1 definição do evento e dos horizontes 24-48 meses
A2 macro e ciclos
A3 monetária, crédito e financeiro
A4 fiscal e dívida
A5 externo, câmbio e commodities
A6 empresas, famílias e emprego
A7 política e instituições
A8 econometria e validação
A9 estratégia de busca e cobertura de 200+ estudos
A10 integridade das fontes e clareza de execução
Responda SOMENTE com um objeto JSON válido, sem markdown, neste formato:
{"A1": {"nota": 0.0, "defeito": "..."}, "A2": {"nota": 0.0, "defeito": "..."}, "A3": {"nota": 0.0, "defeito": "..."}, "A4": {"nota": 0.0, "defeito": "..."}, "A5": {"nota": 0.0, "defeito": "..."}, "A6": {"nota": 0.0, "defeito": "..."}, "A7": {"nota": 0.0, "defeito": "..."}, "A8": {"nota": 0.0, "defeito": "..."}, "A9": {"nota": 0.0, "defeito": "..."}, "A10": {"nota": 0.0, "defeito": "..."}}

=== TEXTO A AVALIAR ===
"""

def safe(label):
    return re.sub(r'[^A-Za-z0-9._-]+', '_', label)

MAXTOK = {}

def content_rule(res, txt):
    """Regra de validade por conteudo, igual para todos e nas duas pontas."""
    A_ = [k for k, _ in AREAS]
    ds = [res[k]["defeito"].strip().lower() for k in A_]
    ns = [res[k]["nota"] for k in A_]
    generic = {"...", "", "nenhum relevante", "nenhum", "n/a", "none", "nenhum relevante.", "não encontrado", "nao encontrado"}
    if all(d == "..." for d in ds):
        return False, "R1 copiou o modelo de JSON"
    if len(set(ns)) == 1 and all(d in generic for d in ds):
        body = re.sub(r"\{.*\}", "", txt or "", flags=re.S)
        if len(body.strip()) < 200:
            return False, f"R2 nota uniforme {ns[0]} sem comentario especifico"
    return True, ""

def extract_json(txt):
    """Leitura tolerante: usa o ULTIMO objeto JSON com as 10 areas; aceita JSON truncado no fim se as 10 notas existirem.
    Nao aceita notas tiradas do raciocinio sem JSON."""
    import reparse_conteudo as RP
    if not txt: return None
    best = None
    for d in reversed(RP.objs(txt)):
        n = RP.norm(d)
        if n:
            if all(n[k]['defeito'].strip() == '...' for k in RP.A):
                best = best or d
                continue
            return d
    if '"A10"' in txt and txt.count('{') >= 10:
        d = RP.loose_any(txt)
        if d and RP.norm(d): return d
    return best

def validate(d):
    """Regras fixadas antes de ver as notas: JSON completo com as 10 areas, cada uma com nota numerica 0-10."""
    if not isinstance(d, dict): return False, "sem JSON completo"
    out = {}
    for k, _ in AREAS:
        v = d.get(k)
        nota = None; defeito = ""
        if isinstance(v, dict):
            nota = v.get("nota", v.get("score")); defeito = str(v.get("defeito", v.get("defect", "")))[:600]
        else:
            nota = v
        if isinstance(nota, str):
            m = re.search(r'\d+(?:[.,]\d+)?', nota); nota = m.group(0).replace(',', '.') if m else None
        try: nota = float(nota)
        except Exception: return False, f"{k} sem nota numerica"
        if not (0 <= nota <= 10): return False, f"{k} fora de 0-10"
        out[k] = {"nota": round(nota, 1), "defeito": defeito}
    return True, out

def classify(err):
    e = (err or "").lower()
    if "no worker can serve" in e: return "sem worker (aihorde)"
    if "404" in e or "410" in e or "not found" in e or "deprecat" in e or "gone" in e or "no endpoints" in e: return "descontinuado ou 404"
    if "per day" in e or "daily" in e or "per-day" in e or "rpd" in e or "neurons" in e or "quota" in e or "kuota" in e or "cota" in e or "resource_exhausted" in e or "credits" in e:
        return "cota diaria esgotada"
    if "context" in e or "too long" in e or "token limit" in e or "413" in e: return "contexto pequeno"
    if "429" in e or "rate limit" in e or "too many" in e or "concurrent" in e: return "limite de taxa (429)"
    if "timeout" in e or "timed out" in e: return "tempo esgotado"
    if re.search(r'\b5\d\d\b', e) or "unavailable" in e or "overloaded" in e or "connection" in e or "urlopen" in e: return "fora do ar ou instavel"
    if "empty" in e: return "resposta vazia"
    return "outro erro"

def retry_after(err):
    m = re.search(r'retry[- _]?after["\s:=]+(\d+)', err or "", re.I)
    return int(m.group(1)) if m else None

def main():
    rodada = sys.argv[1]; prompt_file = sys.argv[2]
    rapidos = "--rapidos" in sys.argv
    outdir = BASE / rodada; (outdir / "modelos").mkdir(parents=True, exist_ok=True)
    logf = open(outdir / "log.txt", "a", buffering=1)
    def log(msg):
        logf.write(time.strftime("%d/%m %H:%M:%S ") + msg + "\n")
    texto = Path(prompt_file).read_text(encoding="utf-8")
    (outdir / "prompt_avaliado.txt").write_text(texto, encoding="utf-8")
    full = RUBRICA + texto
    pool = free_pool.get_pool()
    models = list(pool.models)
    if "--subconjunto" in sys.argv:
        sub = set(json.loads(Path(sys.argv[sys.argv.index("--subconjunto") + 1]).read_text()))
        models = [m for m in models if f"{m.provider}:{m.model}" in sub]
    labels = [f"{m.provider}:{m.model}" for m in models]
    (outdir / "modelos_cadastrados.json").write_text(json.dumps(labels, ensure_ascii=False, indent=0))
    log(f"inicio rodada {rodada}; modelos cadastrados {len(models)}; prompt {prompt_file}; rapidos={rapidos}")

    def state_path(lab): return outdir / "modelos" / (safe(lab) + ".json")
    def load_state(lab):
        p = state_path(lab)
        if p.exists():
            try: return json.loads(p.read_text())
            except Exception: return {}
        return {}
    def save_state(lab, st):
        p = state_path(lab); tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(st, ensure_ascii=False, indent=1)); tmp.replace(p)

    byprov = {}
    for m in models: byprov.setdefault(m.provider, []).append(m)

    def work_model(m, modo="normal"):
        lab = f"{m.provider}:{m.model}"
        st = load_state(lab)
        if st.get("valido"): return
        st.setdefault("label", lab); st.setdefault("provider", m.provider); st.setdefault("model", m.model)
        st.setdefault("tentativas", [])
        prompt = full
        while time.time() < STOP_AT:
            if modo == "adiado":
                if st.get("proxima_ts", 0) > time.time(): return
            fails = len(st["tentativas"])
            if fails >= MAX_ATTEMPTS and not rapidos:
                last = st["tentativas"][-1]
                cl = last.get("classe", "")
                wait = 3600 if cl == "cota diaria esgotada" else 7200
                if cl in ("descontinuado ou 404", "sem worker (aihorde)"):
                    if fails >= MAX_ATTEMPTS + 2: break
                    wait = 3 * 3600
                nxt = time.time() + wait
                if nxt >= STOP_AT: break
                st["proxima_tentativa"] = time.strftime("%d/%m %H:%M", time.localtime(nxt)); st["proxima_ts"] = nxt; save_state(lab, st)
                return  # libera a fila do roteador; sera retomado na passagem de adiados
            elif fails >= 3 and rapidos:
                break
            t0 = time.time()
            try:
                pool._pace_provider(m.provider)
                try:
                    txt = pool._call(m, [{"role": "user", "content": prompt}], False, MAXTOK.get(lab, 12000))
                except Exception as e_mt:
                    mm = re.search(r"less than or equal to (\d+)", str(e_mt))
                    if mm and "max tokens" in str(e_mt).lower():
                        MAXTOK[lab] = int(mm.group(1)); log(f"max_tokens de {lab} ajustado para {mm.group(1)}")
                        txt = pool._call(m, [{"role": "user", "content": prompt}], False, MAXTOK[lab])
                    else:
                        raise
                dt = round(time.time() - t0, 1)
                if not txt or not txt.strip():
                    raise RuntimeError("empty response")
                d = extract_json(txt)
                ok, res = validate(d)
                rec = {"t": time.strftime("%d/%m %H:%M:%S"), "dt": dt, "texto": txt}
                if ok:
                    cok, cwhy = content_rule(res, txt)
                    if not cok:
                        ok = False; res = cwhy
                if ok:
                    rec["status"] = "valida"; st["tentativas"].append(rec)
                    st["valido"] = True; st["notas"] = res; st["texto_resposta"] = txt
                    save_state(lab, st); log(f"OK {lab} ({dt}s)"); return
                rec["status"] = "json_incompleto"; rec["motivo"] = res
                st["tentativas"].append(rec); st["ultimo_texto"] = txt
                save_state(lab, st); log(f"JSON incompleto {lab}: {res}")
                prompt = full + "\n\n(Responda apenas com o objeto JSON completo, com as 10 areas A1 a A10, e escreva em cada campo defeito o principal defeito concreto daquela area, ou nenhum relevante. Nao copie o modelo de formato.)"
            except Exception as e:
                dt = round(time.time() - t0, 1)
                err = str(e)[:500]
                cl = classify(err)
                st["tentativas"].append({"t": time.strftime("%d/%m %H:%M:%S"), "dt": dt, "status": "erro", "erro": err, "classe": cl})
                save_state(lab, st); log(f"ERRO {lab} [{cl}] {err[:160]}")
                ra = retry_after(err)
                n = len(st["tentativas"])
                back = min(300, 20 * (2 ** (n - 1)))
                if ra: back = max(back, min(ra, 900))
                if cl == "limite de taxa (429)": back = max(back, 60)
                time.sleep(back)
                continue
            time.sleep(10)
        st["encerrado"] = time.strftime("%d/%m %H:%M"); save_state(lab, st)

    def provider_worker(prov, ms, sem_n):
        sem = threading.Semaphore(sem_n)
        ths = []
        def run(m, modo="normal"):
            with sem:
                try: work_model(m, modo)
                except Exception as e: log(f"falha interna {m.provider}:{m.model} {e}")
        def passagem(lista, modo):
            ths = []
            for m in lista:
                t = threading.Thread(target=run, args=(m, modo), daemon=True); t.start(); ths.append(t)
                time.sleep(0.5)
            for t in ths: t.join()
        passagem(ms, "normal")
        log(f"roteador {prov} terminou primeira passagem")
        while not rapidos and time.time() < STOP_AT:
            pend = []
            for m in ms:
                st = load_state(f"{m.provider}:{m.model}")
                if st.get("valido") or st.get("encerrado"): continue
                pend.append(m)
            if not pend: break
            passagem(pend, "adiado")
            time.sleep(300)
        log(f"roteador {prov} terminou")

    ths = []
    for prov, ms in byprov.items():
        n = 1 if prov in SERIAL else CONC.get(prov, 1)
        t = threading.Thread(target=provider_worker, args=(prov, ms, n), daemon=True); t.start(); ths.append(t)
    for t in ths: t.join()
    log("fim da rodada")

if __name__ == "__main__":
    main()
