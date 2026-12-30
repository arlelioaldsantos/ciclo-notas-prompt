#!/usr/bin/env python3
"""Roteador de chamadas SOMENTE a modelos gratuitos do free_pool (openrouter sempre excluido).
Distribui as chamadas entre muitos provedores, com ritmo por provedor, bloqueio de provedor que bateu limite diario
ate a virada do dia (UTC), e envio de textos longos apenas a modelos de contexto grande."""
import sys, os, time, json, threading, collections, datetime
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import free_pool

POOL = free_pool.get_pool()
for m in POOL.models:
    if m.provider == "openrouter":
        m.disabled = True

# Provedores que nao entram: openrouter (chave com credito pago), anonimos lentos ou de contexto minusculo.
EXCLUIR = {"openrouter", "aihorde", "mervex", "vlmrun", "pollinations"}
# Contexto pequeno conhecido: nao recebem textos longos.
PEQUENO_CONTEXTO = {"groq", "synap", "plugsky", "mixlayer", "flopmesh", "kado", "agnes"}
INTERVALO = dict(getattr(free_pool, "PROVIDER_MIN_INTERVAL", {}))
INTERVALO.setdefault("gemini", 4.5); INTERVALO.setdefault("cloudflare", 1.5); INTERVALO.setdefault("mistral", 2.5)
INTERVALO.setdefault("groq", 3.0); INTERVALO.setdefault("regolo", 1.5)

LABELS = {}
POR_PROV = collections.defaultdict(list)
for m in POOL.models:
    if m.disabled or m.provider in EXCLUIR:
        continue
    if m.provider != "gemini" and not POOL.keys.get(m.provider) and m.provider not in ("kilo", "grexlabs", "blockrun", "flm", "freeai", "apisfreellm", "vireonix", "tensornet"):
        continue
    LABELS[m.label] = m
    POR_PROV[m.provider].append(m.label)

# Preferencia de modelos por provedor (os mais capazes primeiro); os demais entram depois.
PREFERIDOS = [
 "gemini:gemini-3-flash-preview", "gemini:gemini-3.5-flash", "gemini:gemini-flash-latest", "gemini:gemma-4-31b-it",
 "nvidia:nvidia/nemotron-3.5-super-vl-120b-a12b", "nvidia:nvidia/nemotron-3-ultra-550b-a55b", "nvidia:qwen/qwen4-35b-a3b", "nvidia:z-ai/glm-5.3-flash",
 "cloudflare:@cf/openai/gpt-oss-120b", "cloudflare:@cf/meta/llama-3.3-70b-instruct-fp8-fast", "cloudflare:@cf/meta/llama-4-scout-17b-16e-instruct",
 "mistral:ministral-14b-latest", "mistral:ministral-8b-latest",
 "sealion:aisingapore/Nemotron-SEA-LION-v4.8-120B-A12B", "sealion:aisingapore/Qwen-SEA-LION-v5-27B",
 "regolo:qwen3.5-122b", "regolo:gpt-oss-120b", "regolo:glm5.3",
 "zai:glm-4.7-flash", "zai:glm-4.5-flash",
 "cohere:command-a-03-2025", "cohere:command-r-plus-08-2024",
 "groq:openai/gpt-oss-120b", "groq:qwen/qwen3.8-27b",
 "cerebras:x",
 "crowllm:nemotron-3-ultra-550b-a55b:free", "crowllm:nemotron-3.5-super-vl-120b-a12b:free",
 "requesty:google/gemma-4-31b-it", "meganova:mistralai/Mistral-Small-3.2-24B-Instruct-2506",
 "tokenharbor:deepseek-v4.1-flash:free", "vaaya:openai/gpt-oss-120b:free", "orcarouter:z-ai/glm-5.3-flash-free",
 "kenari:nemotron-3-5-super-vl:free", "inferall:nvidia/nemotron-3.5-super-vl-120b-a12b",
 "aethercomputee:glm-5.4", "bazaarlink:qwen/qwen3.7-flash:free", "supertoken:supertoken/GLM-5.3-Flash",
 "xkiro:qwen/qwen3.8-max:free", "clod:clod/gemma-4-31b-it", "kiosapi:google/gemma-4-26b", "opper:gemini/gemma-4-31b",
 "unorouter:gemini-3.6-flash:free", "inferaft:deepseek-v4.1-flash", "typhoon:typhoon-v2.5-30b-a3b-instruct",
]
def ordem_modelos(prov):
    pref = [l for l in PREFERIDOS if l in LABELS and l.split(":")[0] == prov]
    resto = [l for l in POR_PROV[prov] if l not in pref]
    return (pref + resto)[:3]

class Roteador:
    def __init__(self, estado_path, log_path):
        self.estado_path = Path(estado_path); self.log_path = Path(log_path)
        self.lk = threading.RLock()
        self.prov_lock = collections.defaultdict(threading.Lock)
        self.ultimo = collections.defaultdict(float)
        self.bloq_prov = {}     # prov -> epoch ate quando pular
        self.bloq_mod = {}      # label -> epoch
        self.falhas_seg = collections.Counter()
        self.stats = collections.defaultdict(collections.Counter)
        self.rr = 0
        self.carregar()

    def carregar(self):
        if self.estado_path.exists():
            try:
                d = json.loads(self.estado_path.read_text())
                agora = time.time()
                self.bloq_prov = {k: v for k, v in d.get("bloq_prov", {}).items() if v > agora}
                self.bloq_mod = {k: v for k, v in d.get("bloq_mod", {}).items() if v > agora}
            except Exception:
                pass

    def salvar(self):
        with self.lk:
            self.estado_path.write_text(json.dumps({"bloq_prov": self.bloq_prov, "bloq_mod": self.bloq_mod,
                "stats": {k: dict(v) for k, v in self.stats.items()}}, ensure_ascii=False, indent=1))

    def log(self, **kw):
        kw["ts"] = time.strftime("%d/%m %H:%M:%S")
        with self.lk:
            with open(self.log_path, "a") as f:
                f.write(json.dumps(kw, ensure_ascii=False) + "\n")

    def provedores(self):
        return sorted(POR_PROV)

    def disponivel(self, prov, longo):
        agora = time.time()
        if self.bloq_prov.get(prov, 0) > agora: return False
        if longo and prov in PEQUENO_CONTEXTO: return False
        return any(self.bloq_mod.get(l, 0) <= agora for l in ordem_modelos(prov))

    def escolher(self, evitar_prov=(), longo=False, evitar_labels=()):
        """Escolhe o provedor disponivel usado ha mais tempo (rodizio), fora dos provedores evitados."""
        with self.lk:
            cands = [p for p in POR_PROV if p not in evitar_prov and self.disponivel(p, longo)]
            if not cands:
                return None
            cands.sort(key=lambda p: (self.ultimo[p], p))
            return cands[0]

    def _proximo_desbloqueio(self):
        agora = time.time()
        fut = [v for v in list(self.bloq_prov.values()) + list(self.bloq_mod.values()) if v > agora]
        return min(fut) if fut else None

    def _chamar(self, label, prompt, max_tokens, timeout):
        m = LABELS[label]; res = {}
        def run():
            try:
                res["t"] = POOL._call(m, [{"role": "user", "content": prompt}], json_mode=False, max_tokens=max_tokens)
            except Exception as e:
                try: res["e"] = free_pool._redact(str(e), *[v for v in POOL.keys.values() if isinstance(v, str)])[:300]
                except Exception: res["e"] = str(e)[:200]
        th = threading.Thread(target=run, daemon=True); th.start(); th.join(timeout)
        if th.is_alive(): return None, "timeout"
        if "e" in res: return None, res["e"]
        if not (res.get("t") or "").strip(): return None, "vazio"
        return res["t"], None

    def _classificar_erro(self, prov, label, e, longo):
        el = (e or "").lower()
        agora = time.time()
        diario = any(k in el for k in ("per day", "daily", "used up your", "quota", "rpd", "tokens per day", "trial key", "free tier", "insufficient", "402", "credit"))
        if "402" in el or diario:
            # limite diario: pula o provedor ate a proxima virada UTC (ou 6 h, o que vier antes nao; usa a virada)
            amanha = datetime.datetime.now(datetime.timezone.utc).replace(hour=0, minute=5, second=0, microsecond=0) + datetime.timedelta(days=1)
            self.bloq_prov[prov] = amanha.timestamp()
            return "limite_diario"
        if "413" in el or "too large" in el or "context length" in el or "maximum context" in el or "too long" in el:
            self.bloq_mod[label] = agora + 6 * 3600 if longo else agora + 600
            return "contexto"
        if "429" in el or "rate limit" in el or "too many" in el:
            self.falhas_seg[prov] += 1
            if self.falhas_seg[prov] >= 4:
                self.bloq_prov[prov] = agora + 3600; self.falhas_seg[prov] = 0
            else:
                self.bloq_prov[prov] = agora + 90
            return "ritmo"
        if "timeout" in el or "watchdog" in el:
            self.bloq_mod[label] = agora + 300
            return "timeout"
        if any(k in el for k in ("401", "403", "404", "not found", "decommission", "unavailable")):
            self.bloq_mod[label] = agora + 12 * 3600
            return "indisponivel"
        self.bloq_mod[label] = agora + 120
        return "outro"

    def pedir(self, prompt, validar, papel, longo=False, evitar_prov=(), max_tokens=3500, prazo_s=900, timeout=200):
        """Tenta provedores diferentes ate obter resposta que passe em validar(dict). Devolve (dados, label, provedor, erros)."""
        erros = []; t0 = time.time(); tentados_prov = set(); tentativas = 0
        while time.time() - t0 < prazo_s and tentativas < 14:
            prov = self.escolher(set(evitar_prov) | tentados_prov, longo)
            if prov is None:
                # todos ocupados/bloqueados: espera um pouco se ainda houver prazo
                if len(tentados_prov) >= 3 or not [p for p in POR_PROV if p not in evitar_prov]:
                    break
                time.sleep(20); tentados_prov = set(); continue
            with self.prov_lock[prov]:
                gap = INTERVALO.get(prov, 2.5)
                espera = self.ultimo[prov] + gap - time.time()
                if espera > 0: time.sleep(min(espera, 30))
                self.ultimo[prov] = time.time()
                ok_prov = False
                for label in ordem_modelos(prov):
                    if self.bloq_mod.get(label, 0) > time.time(): continue
                    if longo and prov in PEQUENO_CONTEXTO: break
                    tentativas += 1
                    t1 = time.time()
                    txt, e = self._chamar(label, prompt, max_tokens, timeout)
                    dt = round(time.time() - t1, 1)
                    self.ultimo[prov] = time.time()
                    if txt:
                        try:
                            d = validar(txt)
                            self.stats[prov]["ok"] += 1; self.falhas_seg[prov] = 0
                            self.log(papel=papel, modelo=label, ok=True, s=dt, longo=longo)
                            return d, label, prov, erros
                        except Exception as ex:
                            e = "resposta invalida: " + str(ex)[:80]
                            self.stats[prov]["invalida"] += 1
                            erros.append(label + " " + e)
                            self.log(papel=papel, modelo=label, ok=False, erro=e, s=dt, longo=longo)
                            continue  # tenta proximo modelo do mesmo provedor
                    tipo = self._classificar_erro(prov, label, e, longo)
                    self.stats[prov][tipo] += 1
                    erros.append(label + " " + (e or "")[:90])
                    self.log(papel=papel, modelo=label, ok=False, erro=(e or "")[:160], tipo=tipo, s=dt, longo=longo)
                    if tipo in ("limite_diario", "ritmo"): break
                tentados_prov.add(prov)
        return None, None, None, erros
