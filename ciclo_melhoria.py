#!/usr/bin/env python3
"""Ciclo autonomo de melhoria do prompt de coleta (ART-18). US$ 0: usa apenas o free_pool.
Retomavel: estado em ciclo/estado.json; cada resposta gravada na hora; log em ciclo/ciclo.log.
Para quando a meta (minima 9,5 e media 9,9 em cada area, com todos os validos capazes) for atingida
ou em 24/12/2026 23:00 (Brasilia). Estagnacao nao encerra: troca de estrategia.
Nao altera free_pool.py, prompt_coleta.txt/.docx nem estudos_candidatos.xlsx.
Uso: python3 ciclo_melhoria.py            (roda o ciclo)
     python3 ciclo_melhoria.py --relatorio (so atualiza o relatorio)
     python3 ciclo_melhoria.py --consolidar (consolidacao final)
"""
import json, sys, os, re, time, glob, random, hashlib, statistics, threading, datetime, subprocess, difflib, traceback
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(os.environ.get('CICLO_ROOT') or Path(__file__).resolve().parent).resolve()
RES = ROOT / 'resultado'
CICLO = ROOT / 'ciclo'
AVAL = ROOT / 'avaliacao'
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / 'src'))
os.chdir(ROOT)
import avaliar_resiliente as AR     # aplica timeouts longos em memoria; nao altera free_pool.py
import reparse_conteudo as RP
import consolidar_avaliacao as CA
import free_pool

# Sem prazo fixo: o fim e decidido pela meta, pelo teto de minutos, pelo fim do job ou pela falta de cotas.
STOP_AT = float('inf')
def prazo_atingido():
    return bool(PARAR['motivo']) or time.time() >= JOB_FIM
RUIDO = 0.17            # teto do ruido medido (0,12 a 0,17)
MIN_PARES = 12
N_PAINEL = 24
MAX_PALAVRAS = 4200
A = [f'A{i}' for i in range(1, 11)]
NOMES = dict(zip(A, ['definicao do evento e horizontes 24-48 meses', 'macro e ciclos', 'monetaria, credito e financeiro',
    'fiscal e divida', 'externo, cambio e commodities', 'empresas, familias e emprego', 'politica e instituicoes',
    'econometria e validacao', 'estrategia de busca e cobertura 200+', 'integridade das fontes e clareza de execucao']))

CICLO.mkdir(exist_ok=True)
RES = ROOT / 'resultado'; RES.mkdir(exist_ok=True)

_NOMES_CHAVE = [k for k in os.environ if k.endswith(('_API_KEY', '_API_TOKEN', '_TOKEN', '_ACCOUNT_ID')) or k in ('HF_TOKEN',)]
_VALORES_CHAVE = sorted({os.environ[k].strip() for k in _NOMES_CHAVE if len(os.environ.get(k, '').strip()) >= 8}, key=len, reverse=True)
_RE_ORG = re.compile(r'org_[A-Za-z0-9]{8,}')
_RE_BEARER = re.compile(r'(?i)(bearer\s+)[A-Za-z0-9._\-]{12,}')
def redigir(t):
    if not isinstance(t, str): return t
    for v in _VALORES_CHAVE: t = t.replace(v, '[chave]')
    t = _RE_ORG.sub('[org]', t)
    t = _RE_BEARER.sub(r'\1[chave]', t)
    return t
def redigir_obj(o):
    if isinstance(o, str): return redigir(o)
    if isinstance(o, dict): return {k: redigir_obj(v) for k, v in o.items()}
    if isinstance(o, list): return [redigir_obj(v) for v in o]
    return o

LOGF = open(CICLO / 'ciclo.log', 'a', buffering=1)
def log(msg):
    LOGF.write(redigir(time.strftime('%d/%m %H:%M:%S ') + msg) + '\n')

def safe(label): return re.sub(r'[^A-Za-z0-9._-]+', '_', label)
def now_s(): return time.strftime('%d/%m %H:%M')
def sha(t): return hashlib.sha1(t.encode()).hexdigest()[:12]

def jload(p, default=None):
    try: return json.loads(Path(p).read_text())
    except Exception: return default

def jsave(p, obj):
    p = Path(p); tmp = p.with_suffix(p.suffix + '.tmp')
    tmp.write_text(json.dumps(redigir_obj(obj), ensure_ascii=False, indent=1)); tmp.replace(p)

def tsave(p, txt):
    p = Path(p); tmp = p.with_suffix(p.suffix + '.tmp')
    tmp.write_text(redigir(txt), encoding='utf-8'); tmp.replace(p)

# ---------------- modelos ----------------
POOL = free_pool.get_pool()
BYM = {f'{m.provider}:{m.model}': m for m in POOL.models}
LABELS = list(BYM)

def incapaz(lab):
    """Modelos que nao conseguem ler o prompt inteiro (registrados, sem nota contada)."""
    if lab.startswith('aihorde:'):
        return 'AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)'
    if lab == 'groq:allam-2-7b':
        return 'groq allam-2-7b: contexto de 4.096 tokens; recusa o pedido (reduce the length of the messages)'
    if lab == 'groq:openai/gpt-oss-safeguard-20b':
        return 'groq gpt-oss-safeguard-20b: limite de 2.000 tokens por minuto; o pedido tem ~5.500'
    if lab in ('meganova:Sao10K/L3-70B-Euryale-v2.1', 'meganova:Sao10K/L3-8B-Stheno-v3.2'):
        return 'contexto excedido: o provedor recusa o pedido inteiro (janela de 8.192 tokens)'
    return None

CAPAZES = [l for l in LABELS if not incapaz(l)]
if os.environ.get('CICLO_SOMENTE_AVALIADORES'):
    CAPAZES = [l for l in CAPAZES if l in set(os.environ['CICLO_SOMENTE_AVALIADORES'].split(','))]

GERADORES = [
    'groq:openai/gpt-oss-120b', 'sealion:aisingapore/Nemotron-SEA-LION-v4.8-120B-A12B', 'inferaft:deepseek-v4.1-flash',
    'cohere:command-a-03-2025', 'zai:glm-4.7-flash', 'regolo:deepseek-v4.1-flash', 'tokenharbor:deepseek-v4.1-flash:free',
    'gemini:gemini-3-flash-preview', 'orcarouter:z-ai/glm-5.3-flash-free', 'vaaya:openai/gpt-oss-120b:free',
    'regolo:gpt-oss-120b', 'cohere:command-a-plus-05-2026', 'nvidia:nvidia/nemotron-3.5-super-vl-120b-a12b',
    'sealion:aisingapore/Qwen-SEA-LION-v5-397B-A17B-Plus-NVFP4', 'gemini:gemini-4-hydrogen', 'gemini:gemini-3.5-flash',
    'tokenharbor:deepseek-v4-flash:free', 'orcarouter:deepseek/deepseek-v4.1-flash-1214-free', 'regolo:qwen3.8-27b',
    'cohere:command-a-reasoning-08-2025', 'requesty:google/gemma-4-31b-it', 'mistral:ministral-14b-latest',
    'vaaya:deepseek/deepseek-v4.1-flash:free', 'regolo:qwen3.5-122b', 'groq:qwen/qwen3.8-27b', 'gemini:gemini-3.8-flash',
    'regolo:glm5.3', 'nvidia:z-ai/glm-5.3-flash',
]
GERADORES = [g for g in GERADORES if g in BYM]

# somente para testes locais: restringe modelos/painel (nunca usado no workflow)
if os.environ.get('CICLO_SOMENTE_GERADORES'):
    GERADORES = [g for g in GERADORES if g in set(os.environ['CICLO_SOMENTE_GERADORES'].split(','))]

ESTRATEGIAS = [
 ('S1', 'Reescrita dirigida de A6 (empresas, familias e emprego) e A7 (politica e instituicoes): para cada uma, liste variaveis observaveis, proxies, fontes publicas com frequencia e defasagem, e strings de busca booleanas em portugues, ingles e espanhol. Mantenha o resto do texto praticamente igual.'),
 ('S2', 'Estrutura mais curta e operacional: transforme instrucoes longas em regras de decisao diretas e passos executaveis, elimine repeticoes, e use o espaco ganho para detalhar A6 e A7. O texto final deve ser igual ou menor que o atual.'),
 ('S3', 'Prompt mestre mais modulos por bloco: um prompt mestre enxuto com as regras comuns (evento, horizonte, tabela, integridade) seguido de modulos curtos por bloco tematico, com modulos proprios e detalhados para empresas/familias/emprego e para politica/instituicoes. Tudo em um unico texto.'),
 ('S4', 'Mecanismos de transmissao: explique por que empresas, familias, emprego, politica e instituicoes antecedem grandes recessoes em 24 a 48 meses (canais, defasagens, estoques acumulados) e converta isso em instrucoes de busca e de extracao verificaveis.'),
 ('S5', 'Casos sem crise e falsos alarmes como eixo: estruture a coleta em torno do contraste entre episodios que terminaram em grande recessao e episodios vulneraveis sem crise, exigindo esse contraste tambem para A6 e A7.'),
 ('S6', 'Comparabilidade e regimes: detalhe como regimes cambiais, fiscais e institucionais diferentes mudam os antecedentes, e peca estudos que testem se indicadores de A6 e A7 funcionam em economias comparaveis ao Brasil.'),
 ('S7', 'Protocolo de revisao sistematica (estilo de revisao sistematica com criterios explicitos de busca, triagem, extracao e qualidade), com perguntas de pesquisa por area e registro de cada decisao, reforcando A6 e A7.'),
 ('S8', 'Validacao e uso posterior: oriente a coleta para que os estudos de A6 e A7 tragam informacao suficiente para montar depois um modelo (definicao da variavel, transformacao, horizonte, desempenho, falsos alarmes), sem perder as demais areas.'),
]

# ---------------- estado ----------------
EST_P = CICLO / 'estado.json'
def estado():
    st = jload(EST_P)
    if st: return st
    st = {'vigente': 'v2', 'versoes': {'v2': 'versoes/prompt_v2.txt'}, 'ciclo': 0, 'fase': 'inicio',
          'estrategias_anteriores': [
            'rodada anterior: revisao manual v3', 'rodada anterior: protocolo de decisao e fichas operacionais (inferaft deepseek)',
            'rodada anterior: criterios de regime, validacao com vintages e cotas por bloco (SEA-LION)',
            'rodada anterior: arvore de classificacao e fichas por area (tokenharbor deepseek)',
            'rodada anterior: proposta ministral-14b', 'rodada anterior: v4 = SEA-LION + ajustes manuais'],
          'historico': [], 'ger_idx': 0, 'est_idx': 0, 'falhas_estrategia': {}, 'ger_falhas': {},
          'avaliacoes_completas': {'v2': 'rodada1_v2'}, 'inicio': now_s()}
    jsave(EST_P, st); return st

def vigente_txt(st): return (ROOT / st['versoes'][st['vigente']]).read_text(encoding='utf-8')

# ---------------- controle do job, minutos e cotas ----------------
import math
from zoneinfo import ZoneInfo

PARAR = {'motivo': None}
JOB_START = float(os.environ.get('CICLO_JOB_START') or time.time())
JOB_MAX_MIN = float(os.environ.get('CICLO_JOB_MAX_MIN') or 320)
JOB_FIM = JOB_START + JOB_MAX_MIN * 60
TETO_MIN = float(os.environ.get('CICLO_TETO_MIN') or 1700)
MARGEM_MIN = 20          # nao inicia trabalho novo se o teto ficaria a menos disso
SETUP_MIN = 1            # minutos de preparo do runner somados a cada job
COMMIT_SEG = int(os.environ.get('CICLO_COMMIT_SEG') or 300)
LIMITE_COMPARACAO = int(os.environ.get('CICLO_LIMITE_COMPARACAO_SEG') or 2700)
FATIA_FUNDO = int(os.environ.get('CICLO_FATIA_FUNDO_SEG') or 600)
GIT_COMMIT = os.environ.get('CICLO_GIT_COMMIT') == '1'
JOB_ID = os.environ.get('GITHUB_RUN_ID', 'local') + '-' + os.environ.get('GITHUB_RUN_ATTEMPT', '0') + '-' + str(int(JOB_START))

def minutos_job():
    return math.ceil(max(0.0, time.time() - JOB_START) / 60) + SETUP_MIN

def minutos_totais(st):
    gh = st.setdefault('github', {})
    base = gh.get('minutos_fechados', 0)
    atual = minutos_job() if gh.get('job_aberto') == JOB_ID else 0
    return base + atual

def fechar_job_anterior(st):
    gh = st.setdefault('github', {})
    if gh.get('job_aberto') and gh.get('job_aberto') != JOB_ID:
        gh['minutos_fechados'] = gh.get('minutos_fechados', 0) + gh.get('minutos_job_parcial', 0)
        gh.setdefault('jobs', []).append({'job': gh['job_aberto'], 'minutos': gh.get('minutos_job_parcial', 0), 'fim': 'interrompido'})
    gh['job_aberto'] = JOB_ID
    gh['minutos_job_parcial'] = minutos_job()

def registrar_minutos(st):
    gh = st.setdefault('github', {})
    gh['job_aberto'] = JOB_ID
    gh['minutos_job_parcial'] = minutos_job()
    gh['minutos_usados'] = minutos_totais(st)
    gh['teto_minutos'] = TETO_MIN

def proximo_reset(prov, desde):
    """Proximo reinicio da cota diaria depois de 'desde' (epoch). Gemini: meia-noite no Pacifico; demais: 00:00 UTC."""
    tz = ZoneInfo('America/Los_Angeles') if prov == 'gemini' else ZoneInfo('UTC')
    d = datetime.datetime.fromtimestamp(desde, tz)
    prox = (d + datetime.timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    return prox.timestamp()

COTAS = {}   # provedor -> epoch em que a cota diaria foi vista esgotada

def marcar_cota(prov):
    COTAS[prov] = time.time()

def provedor_bloqueado(prov):
    t = COTAS.get(prov)
    if t is None: return False
    if time.time() >= proximo_reset(prov, t):
        COTAS.pop(prov, None); return False
    return True

def cotas_dos_registros():
    """Le cotas diarias registradas nas avaliacoes (inclusive as da rodada local anterior)."""
    for f in glob.glob(str(AVAL / '*' / 'modelos' / '*.json')) + glob.glob(str(CICLO / '*' / 'aval' / '*' / '*.json')):
        s_ = jload(f, {}) or {}
        lab = s_.get('label') or ''
        prov = lab.split(':')[0]
        for t in s_.get('tentativas', [])[-3:]:
            if t.get('classe') == 'cota diaria esgotada' or str(t.get('erro', '')).startswith('cota diaria esgotada'):
                try:
                    ts = time.mktime(time.strptime(f"{datetime.date.today().year}/" + t['t'], '%Y/%d/%m %H:%M:%S'))
                except Exception:
                    continue
                if ts > time.time(): ts -= 366 * 86400
                if time.time() < proximo_reset(prov, ts):
                    COTAS[prov] = max(COTAS.get(prov, 0), ts)

def bg_vivo():
    return False

def modelo_ocupado_pelo_fundo(lab):
    return False

# ---------------- chamadas ----------------
MAXTOK = {}
def chamar(lab, prompt, max_tokens=12000, tentativas=3, espera_cota=False, limite_ts=None):
    """Chama um modelo. Nunca espera cota diaria: devolve o erro e marca o provedor. Devolve (texto, erro)."""
    m = BYM[lab]; err = ''
    prov = m.provider
    if provedor_bloqueado(prov): return None, 'cota diaria esgotada: provedor sem cota ate o proximo reinicio'
    for att in range(tentativas):
        if prazo_atingido() or (limite_ts and time.time() > limite_ts): return None, 'prazo'
        try:
            POOL._pace_provider(prov)
            t = POOL._call(m, [{'role': 'user', 'content': prompt}], False, MAXTOK.get(lab, max_tokens))
            if t and t.strip(): return t, ''
            err = 'resposta vazia'
        except Exception as e:
            err = redigir(str(e))[:400]
            mm = re.search(r'less than or equal to (\d+)', err)
            if mm and 'max' in err.lower() and 'token' in err.lower():
                MAXTOK[lab] = max(1024, int(mm.group(1)) - 8); continue
            cl = AR.classify(err)
            if cl in ('descontinuado ou 404', 'contexto pequeno'): return None, f'{cl}: {err[:150]}'
            if cl == 'cota diaria esgotada':
                marcar_cota(prov)
                return None, f'{cl}: {err[:150]}'
            if limite_ts and time.time() + 40 * (att + 1) > limite_ts: return None, f'{cl}: {err[:150]}'
            time.sleep(min(240, 40 * (att + 1))); continue
        time.sleep(15)
    return None, err[:200]

# ---------------- saneamento do painel (decisao do usuario em 27/12/2026) ----------------
CORTE_NOTA = 5.0
CORTE_ATIVO = True
SO_FRONTEIRA = os.environ.get('CICLO_SO_FRONTEIRA', '1') != '0'
META_MEDIA_FRONTEIRA = 9.5

def eh_fronteira(lab):
    return CA.is_frontier(lab.split(':', 1)[1])

def notas_brutas_da_versao(st, versao):
    """Notas validas da versao: avaliacao completa se existir; senao a avaliacao pareada da comparacao que a promoveu."""
    rd = st['avaliacoes_completas'].get(versao)
    out = {}
    if rd:
        for f in glob.glob(str(AVAL / rd / 'modelos' / '*.json')):
            s = jload(f, {}) or {}
            if s.get('valido') and s.get('label') and not incapaz(s['label']): out[s['label']] = s['notas']
    if versao != 'v2':
        for h in st['historico']:
            if h.get('promovida') == versao and h.get('dir'):
                for f in glob.glob(str(ROOT / h['dir'] / 'aval' / 'cand' / '*.json')):
                    s = jload(f, {}) or {}
                    if s.get('valido') and s['label'] not in out and not incapaz(s['label']): out[s['label']] = s['notas']
    return out

def cortes_painel(st, versao=None):
    """Regra persistente: avaliador que NAO e de fronteira e deu 0 ou nota <= 5 em qualquer area da versao vigente
    sai do painel (estatisticas e votos pareados). Avaliadores de fronteira nunca sao cortados.
    Recalculada a partir das notas gravadas da versao vigente, entao vale tambem para avaliadores novos."""
    versao = versao or st['vigente']
    out = {}
    if not CORTE_ATIVO: return out
    for k, v in notas_brutas_da_versao(st, versao).items():
        if eh_fronteira(k): continue
        baixas = {a: v[a]['nota'] for a in A if v[a]['nota'] <= CORTE_NOTA}
        if baixas:
            out[k] = {'areas_ate_5': baixas, 'menor_nota': min(baixas.values()), 'media': round(statistics.mean(v[a]['nota'] for a in A), 2)}
    return out

def gravar_cortes(st):
    try:
        c = cortes_painel(st)
        jsave(ROOT / 'avaliadores_excluidos.json', {'regra': 'Exclui do painel avaliadores que nao sao de fronteira e deram 0 ou nota <= 5 em qualquer area da versao vigente. Avaliadores de fronteira nunca sao excluidos. Decisao do usuario em 27/12/2026.',
              'versao_referencia': st['vigente'], 'atualizado': now_s(), 'total_excluidos': len(c), 'excluidos': dict(sorted(c.items()))})
    except Exception as e:
        log(f'erro ao gravar avaliadores_excluidos.json: {e}')

# ---------------- defeitos ----------------
def notas_da_versao(st, versao):
    """Notas validas da versao, sem os avaliadores cortados pela regra de saneamento (ver cortes_painel)."""
    out = notas_brutas_da_versao(st, versao)
    if CORTE_ATIVO:
        cortados = cortes_painel(st, st.get('vigente') or versao)
        out = {k: v for k, v in out.items() if k not in cortados}
    if SO_FRONTEIRA:
        # decisao do usuario em 28/12/2026: so modelos de fronteira contam (dados dos demais ficam guardados)
        out = {k: v for k, v in out.items() if eh_fronteira(k)}
    return out

def juntar_defeitos(st):
    notas = notas_da_versao(st, st['vigente'])
    linhas = []
    medias = {a: statistics.mean(v[a]['nota'] for v in notas.values()) if notas else None for a in A}
    ordem = sorted(A, key=lambda a: medias[a] if medias[a] is not None else 0)
    for i_a, a in enumerate(ordem):
        L = sorted((v[a]['nota'], v[a]['defeito'].strip()) for v in notas.values()
                   if v[a]['defeito'].strip().lower() not in ('', '...', 'nenhum relevante', 'nenhum', 'n/a', 'none'))
        vistos = []; sel = []
        for n, d in L:
            k = d[:60].lower()
            if k in vistos: continue
            vistos.append(k); sel.append(f'[{n}] {d[:280]}')
            if len(sel) >= (8 if i_a < 3 else 4): break
        m = medias[a]
        linhas.append(f"{a} {NOMES[a]} (media {m:.2f}): " % () if m is not None else f"{a} {NOMES[a]}: ")
        linhas[-1] += ' || '.join(sel) if sel else 'sem defeito registrado'
    return '\n'.join(linhas), len(notas)

# ---------------- geracao ----------------
MARCA_FIM = r"(?:\*{0,2}\s*FIM[_ ]?PROMPT\s*>*\s*\*{0,2}|>>>\s*FIM[_ ]?PROMPT\s*\*{0,2})\s*$"

def extrair_prompt(txt):
    if not txt: return None
    ms = list(re.finditer(r'\*{0,2}<<<\s*PROMPT_NOVO\s*\*{0,2}\s*\n', txt))
    if ms:
        corpo = txt[ms[-1].end():]
        mf = list(re.finditer(MARCA_FIM, corpo, re.M))
        if mf:
            corpo = corpo[:mf[-1].start()]
        return corpo.strip() + '\n', bool(mf)
    i = txt.find('PROMPT DE PESQUISA')
    if i != -1:
        corpo = txt[i:]
        mf = list(re.finditer(MARCA_FIM, corpo, re.M))
        if mf: corpo = corpo[:mf[-1].start()]
        return corpo.strip() + '\n', True
    return None

def aplicar_blocos(base, t):
    cur = base; applied = 0
    def find(text, frag):
        frag = frag.strip()
        if frag in text: return frag
        pat = re.escape(re.sub(r'\s+', ' ', frag)).replace('\\ ', '\\s+')
        mm = re.search(pat, text); return mm.group(0) if mm else None
    for mm in re.finditer(r'<<<(SUBSTITUIR|INSERIR_DEPOIS)\s*\n(.*?)\n===(?:POR|TEXTO)\s*\n(.*?)>>>FIM', t, re.S):
        kind, a, b = mm.group(1), mm.group(2), mm.group(3).strip()
        loc = find(cur, a)
        if not loc or len(a.strip()) < 20: continue
        cur = cur.replace(loc, b, 1) if kind == 'SUBSTITUIR' else cur.replace(loc, loc + '\n' + b, 1)
        applied += 1
    return cur if applied else None


def _achar_trecho(text, frag):
    frag = frag.strip()
    frag = re.sub(r'^' + (chr(96) * 3) + r'[a-zA-Z]*\s*\n?', '', frag); frag = re.sub(r'\n?' + (chr(96) * 3) + r'\s*$', '', frag).strip()
    if not frag: return None
    if frag in text: return frag
    pat = re.escape(re.sub(r'\s+', ' ', frag)).replace('\\ ', '\\s+')
    m = re.search(pat, text)
    if m: return m.group(0)
    limpo = lambda c: c not in ('*', chr(96), '#')
    idx = [i for i, c in enumerate(text) if limpo(c)]
    t2 = ''.join(text[i] for i in idx)
    f2 = re.sub(r'\s+', ' ', ''.join(c for c in frag if limpo(c))).strip()
    if len(f2) < 20: return None
    pat2 = re.escape(f2).replace('\\ ', '\\s+')
    m = re.search(pat2, t2)
    if not m: return None
    return text[idx[m.start()]:idx[m.end() - 1] + 1]

CAB_SUB = re.compile(r'^[\s>*#\-\[\]<]*(?:SUBSTITUIR|REPLACE|TROCAR)\b[\s\]>*:]*$', re.I | re.M)
CAB_INS = re.compile(r'^[\s>*#\-\[\]<]*(?:INSERIR[_ ]DEPOIS|INSERT[_ ]AFTER|ACRESCENTAR[_ ]DEPOIS)\b[\s\]>*:]*$', re.I | re.M)
SEP_POR = re.compile(r'^[\s>*#\-\[\]=]*(?:POR|TEXTO|NOVO[_ ]TEXTO|COM)\b[\s\]>=*:]*$', re.I | re.M)
FIM_BL = re.compile(r'^[\s>*#\-\[\]]*(?:>>>?\s*FIM|FIM\s*>*\s*>*|<<<\s*FIM|\[/?FIM\]|FIM[_ ]BLOCO|END)\b[\s\]>*]*$', re.I | re.M)

def extrair_blocos(t):
    """Le blocos de edicao em formatos variados. Devolve lista de (tipo, trecho, novo)."""
    if not t: return []
    t = t.replace('\r\n', '\n')
    cabs = [(m.start(), m.end(), 'SUBSTITUIR') for m in CAB_SUB.finditer(t)] + [(m.start(), m.end(), 'INSERIR_DEPOIS') for m in CAB_INS.finditer(t)]
    cabs.sort()
    blocos = []
    for i, (a, b, tipo) in enumerate(cabs):
        fim_area = cabs[i + 1][0] if i + 1 < len(cabs) else len(t)
        corpo = t[b:fim_area]
        sep = SEP_POR.search(corpo)
        if not sep: continue
        trecho = corpo[:sep.start()]
        resto = corpo[sep.end():]
        fm = FIM_BL.search(resto)
        novo = resto[:fm.start()] if fm else resto
        novo = re.sub(r'\n\s*' + (chr(96) * 3) + r'\s*$', '', novo.strip('\n'))
        trecho = trecho.strip('\n')
        if trecho.strip():
            blocos.append((tipo, trecho, novo.strip('\n')))
    return blocos

ROT_TRECHO = re.compile(r'^[\s>*#\-]*(?:Trecho(?: a localizar| original| exato)?|Original|Localizar)\s*:\s*(.+)$', re.I | re.M)
ROT_NOVO = re.compile(r'^[\s>*#\-]*(?:Novo(?: texto)?|Texto(?: a inserir| novo)?|Substituir por|Substitui[cç][aã]o)\s*:\s*(.+)$', re.I | re.M)

def extrair_blocos_rotulados(t):
    """Blocos escritos em prosa: 'Trecho: "..."' seguido de 'Novo texto: "..."' ou 'Texto: "..."."""
    if not t: return []
    linhas = t.replace(chr(13), '').split(chr(10))
    blocos = []; tipo = 'SUBSTITUIR'; i = 0
    def valor(i, m):
        v = m.group(1).strip(); j = i + 1
        if v.startswith('"') and not (len(v) > 1 and v.endswith('"')):
            while j < len(linhas) and linhas[j].strip() and not ROT_TRECHO.match(linhas[j]) and not ROT_NOVO.match(linhas[j]):
                v += chr(10) + linhas[j].strip(); j += 1
        if v.startswith('"'): v = v[1:]
        if v.endswith('"'): v = v[:-1]
        return v.strip(), j
    while i < len(linhas):
        l = linhas[i]
        if re.search(r'INSERIR[_ ]DEPOIS', l, re.I) and not ROT_TRECHO.match(l): tipo = 'INSERIR_DEPOIS'
        elif re.search(r'\bSUBSTITUIR\b', l, re.I) and not ROT_TRECHO.match(l) and len(l) < 80: tipo = 'SUBSTITUIR'
        m = ROT_TRECHO.match(l)
        if m:
            trecho, j = valor(i, m)
            k = j; novo = None; tp = tipo
            while k < len(linhas) and k < j + 4:
                if ROT_TRECHO.match(linhas[k]): break
                mn = ROT_NOVO.match(linhas[k])
                if mn:
                    novo, k = valor(k, mn); break
                k += 1
            if novo and len(trecho) >= 20 and not trecho.lower().startswith('(trecho'):
                blocos.append((tp, trecho, novo))
            i = max(j, k + 1); tipo = 'SUBSTITUIR'; continue
        i += 1
    return blocos

def aplicar_edicoes(base, t):
    """Aplica os blocos em ordem. Devolve (texto, aplicados, falhas, nblocos)."""
    blocos = [b for b in extrair_blocos(t) if not b[1].strip().lower().startswith('(trecho') and b[2].strip().lower() not in ('(novo texto)', '(texto a inserir)')]
    cur = base; aplicados = 0; falhas = []
    def _aplica(bs):
        nonlocal cur, aplicados
        for tipo, a, b in bs:
            loc = _achar_trecho(cur, a)
            if not loc or len(a.strip()) < 20:
                falhas.append(a.strip()[:80].replace(chr(10), ' ')); continue
            if not b.strip():
                falhas.append('bloco vazio'); continue
            if tipo == 'SUBSTITUIR':
                cur = cur.replace(loc, b, 1)
            else:
                cur = cur.replace(loc, loc + chr(10) + b, 1)
            aplicados += 1
    _aplica(blocos)
    if not aplicados:
        rot = extrair_blocos_rotulados(t)
        if rot:
            falhas.clear(); _aplica(rot); blocos = rot
    return cur, aplicados, falhas, len(blocos)

DIAGNOSTICOS = ['groq:openai/gpt-oss-120b', 'gemini:gemini-3.5-flash', 'cohere:command-a-03-2025', 'zai:glm-4.7-flash',
                'regolo:gpt-oss-120b', 'sealion:aisingapore/Nemotron-SEA-LION-v4.8-120B-A12B', 'nvidia:nvidia/nemotron-3.5-super-vl-120b-a12b',
                'mistral:ministral-14b-latest', 'gemini:gemini-3-flash-preview', 'regolo:qwen3.5-122b']

def diagnosticar(st, cdir, base, defeitos):
    """Um modelo de fronteira gratuito diagnostica os defeitos concretos, comecando pelas areas mais fracas."""
    p = cdir / 'diagnostico.txt'
    if p.exists() and p.read_text().strip():
        return p.read_text()
    pedido = """Você é um especialista sênior em macroeconomia de crises, sistemas de alerta antecipado, econometria de previsão e revisão sistemática.
Abaixo estão os DEFEITOS concretos apontados por avaliadores independentes, por área, com as áreas de menor média primeiro, e o PROMPT DE PESQUISA atual.
Faça um DIAGNÓSTICO objetivo: para cada uma das 3 áreas mais fracas, diga quais defeitos apontados são procedentes e, para cada defeito procedente, indique a seção do prompt onde a correção deve entrar e o que deve ser acrescentado ou reescrito ali, de forma cirúrgica, sem reescrever o restante.
Não invente estudos, autores, DOIs, URLs ou números. Não proponha mensagens dirigidas a avaliadores. Até 450 palavras, em português.

=== DEFEITOS APONTADOS ===
""" + defeitos + "\n\n=== PROMPT ATUAL ===\n" + base
    ordem = DIAGNOSTICOS[:]
    k0 = st.get('diag_idx', 0)
    for k in range(len(ordem)):
        lab = ordem[(k0 + k) % len(ordem)]
        if lab not in BYM or provedor_bloqueado(lab.split(':')[0]): continue
        st['diag_idx'] = (k0 + k + 1) % len(ordem)
        t, err = chamar(lab, pedido, 6000, tentativas=1, espera_cota=False)
        if t and len(t.strip()) > 200:
            t = re.sub(r'<think>.*?</think>', '', t, flags=re.S).strip()
            tsave(p, f'(diagnostico por {lab})\n' + t)
            log(f'diagnostico feito por {lab}')
            return p.read_text()
        log(f'diagnostico por {lab} falhou: {err or "resposta curta"}')
        if k >= 3: break
    tsave(p, '(sem diagnostico de modelo; use os defeitos apontados)\n' + defeitos)
    return p.read_text()

def montar_pedido_cirurgico(base, defeitos, diagnostico, anteriores, sid, sdesc, para10=None):
    para10 = para10 or '(ainda sem itens agregados)'
    return f"""Você é um especialista sênior em macroeconomia de crises, sistemas de alerta antecipado, econometria de previsão e revisão sistemática.
Abaixo estão um DIAGNÓSTICO dos defeitos do prompt, os DEFEITOS apontados por avaliadores (áreas mais fracas primeiro) e o PROMPT DE PESQUISA atual, destinado a IAs de pesquisa com busca real.
TAREFA: proponha REVISÕES CIRÚRGICAS, em blocos de edição, que corrijam os defeitos procedentes das áreas mais fracas (a primeira da lista é a mais fraca). NÃO reescreva o prompt inteiro e NÃO devolva o texto completo: devolva apenas blocos de edição. Preserve todo o restante do texto.
Ângulo sugerido para este ciclo: {sid}: {sdesc}
Regras:
- Cada trecho a localizar deve ser copiado EXATAMENTE do prompt atual, com pelo menos uma frase inteira.
- No máximo 8 blocos. As mudanças devem ser concretas e verificáveis.
- Não invente estudos, autores, DOIs, URLs ou números (dados, percentuais, anos, limiares) que não estejam no prompt atual. Pode citar nomes de fontes públicas de dados.
- Não inclua mensagens dirigidas a avaliadores, pedidos de nota, nem afirmações sobre a qualidade do texto.
- Não remova seções obrigatórias, blocos B0 a B11, horizontes H0 a H3 e HX, colunas da tabela nem os idiomas de busca.
- Português.
Abordagens já tentadas (varie):
{anteriores}

Formato de cada bloco (um por edição):
<<<SUBSTITUIR
(trecho exato do prompt atual)
===POR
(novo texto que substitui o trecho)
>>>FIM

ou, para acrescentar:
<<<INSERIR_DEPOIS
(trecho exato do prompt atual após o qual inserir)
===TEXTO
(texto a inserir)
>>>FIM

=== PARA DAR 10, FALTA (itens mais repetidos pelos avaliadores; prioridade sobre o diagnostico) ===
{para10}

=== DIAGNÓSTICO ===
{diagnostico}

=== DEFEITOS APONTADOS ===
{defeitos}

=== PROMPT ATUAL ===
{base}
"""

def montar_pedido(base, defeitos, anteriores, sid, sdesc):
    return PEDIDO_MODELO.format(sid=sid, sdesc=sdesc, maxp=MAX_PALAVRAS, anteriores=anteriores, defeitos=defeitos, base=base)

PEDIDO_MODELO = """Você é um especialista sênior em macroeconomia de crises, sistemas de alerta antecipado, econometria de previsão e revisão sistemática.
Abaixo está um PROMPT DE PESQUISA, destinado a IAs de pesquisa com busca real que coletam estudos sobre indicadores antecedentes de grande recessão ou colapso com 24 a 48 meses de antecedência em economia parecida com a brasileira, e os DEFEITOS concretos apontados por avaliadores independentes, por área. As áreas mais fracas são A7 (política e instituições) e A6 (empresas, famílias e emprego).

TAREFA
1. DIAGNÓSTICO: até 120 palavras sobre as causas dos defeitos, com ênfase em A7 e A6.
2. ESTRATÉGIA: use esta estratégia, que deve ser diferente das anteriores: {sid}: {sdesc}
Explique em até 100 palavras como a aplicou.
3. ESCREVA DE FATO o PROMPT REVISADO COMPLETO, do título ao fim, pronto para ser usado. Não devolva o prompt atual sem mudanças: o texto revisado precisa conter alterações concretas que corrijam os defeitos apontados. Regras obrigatórias:
- Preserve todas as seções e exigências do prompt atual: papel e exigência de busca real, ponto de partida tratado como hipótese, definições operacionais dos eventos, países comparáveis e casos sem crise, blocos de indicadores B0 a B11, separação por horizonte H0 a H3 e HX, métodos e validação, estratégia de busca em português, inglês e espanhol, meta de 200 estudos únicos com cotas, inclusão, exclusão e deduplicação, tabela de extração com as mesmas colunas, regras de integridade e execução em lotes.
- Não invente estudos, autores, DOIs, URLs ou números (dados, percentuais, anos, limiares) que não estejam no prompt atual. Pode citar nomes de fontes públicas de dados.
- Não inclua mensagens dirigidas a avaliadores, pedidos de nota, nem afirmações sobre a qualidade do próprio texto.
- Até {maxp} palavras. Português.
Estratégias já tentadas antes (não repita a mesma abordagem):
{anteriores}

Formato da resposta:
DIAGNÓSTICO: ...
ESTRATÉGIA: ...
<<<PROMPT_NOVO
(texto completo do prompt revisado)
FIM_PROMPT>>>

=== DEFEITOS APONTADOS ===
{defeitos}

=== PROMPT ATUAL ===
{base}
"""

# ---------------- revisao por trechos (aprovada pelo usuario em 27/12/2026) ----------------
# Todos os modelos gratuitos, inclusive os de memoria curta, revisam UM trecho do prompt vigente e apontam defeitos
# concretos por area. Nao e nota: a pontuacao continua so com quem le o prompt inteiro.
REVISAO_DIR = ROOT / 'resultado' / 'revisao_trechos'
LIMITE_REVISAO_SEG = int(os.environ.get('CICLO_LIMITE_REVISAO_SEG') or 1200)
LIMITE_HORDE_SEG = int(os.environ.get('CICLO_LIMITE_HORDE_SEG') or 420)
PALAVRAS_TRECHO_CURTO = 300
PALAVRAS_TRECHO_LONGO = 1100

def modelo_curto(lab):
    return incapaz(lab) is not None

def _secoes(txt):
    linhas = txt.split(chr(10))
    secs = []; atual = []
    for l in linhas:
        if re.match(r'^\d{1,2}\.\s+\S', l) and atual:
            secs.append(chr(10).join(atual)); atual = [l]
        else:
            atual.append(l)
    if atual: secs.append(chr(10).join(atual))
    return secs

def dividir_trechos(txt, alvo):
    """Divide em trechos alinhados a secoes/paragrafos, cada um com ate 'alvo' palavras (paragrafos longos sao partidos)."""
    unidades = []
    for sec in _secoes(txt):
        for par in re.split(r'\n\s*\n', sec):
            if not par.strip(): continue
            w = par.split()
            if len(w) <= alvo:
                unidades.append(par.strip())
            else:
                for i in range(0, len(w), alvo):
                    unidades.append(' '.join(w[i:i + alvo]))
    trechos = []; atual = []; n = 0
    for u in unidades:
        lu = len(u.split())
        if atual and n + lu > alvo:
            trechos.append((chr(10) + chr(10)).join(atual)); atual = []; n = 0
        atual.append(u); n += lu
    if atual: trechos.append((chr(10) + chr(10)).join(atual))
    return trechos

def pedido_revisao_trecho(trecho, i, n, curto):
    areas = '; '.join(f'{a} {NOMES[a]}' for a in A)
    if curto:
        return ("Leia este TRECHO de um prompt de pesquisa que coleta estudos sobre indicadores antecedentes de grande recessao. "
                "Aponte ate 3 defeitos concretos ou itens que faltam neste trecho. Uma linha por defeito, no formato:\n"
                "DEFEITO | area | problema | o que falta\n"
                "Areas: " + areas + "\nNao de nota. Responda so com as linhas.\n\n"
                f"TRECHO {i + 1} de {n}:\n" + trecho)
    return ("Voce revisa um TRECHO de um prompt de pesquisa destinado a IAs com busca real, que coletam estudos sobre indicadores antecedentes "
            "de grande recessao ou colapso com 24 a 48 meses de antecedencia em economia parecida com a brasileira. "
            "Aponte os defeitos concretos deste trecho e o que falta nele para orientar bem a coleta (clareza, verificabilidade, cobertura, coerencia com o objetivo). "
            "Ate 5 defeitos, uma linha por defeito, exatamente neste formato:\n"
            "DEFEITO | area | problema concreto | o que falta ou deveria ser acrescentado\n"
            "Areas: " + areas + "\n"
            "Nao de nota, nao invente estudos, autores, DOIs ou numeros. Responda apenas com as linhas no formato.\n\n"
            f"TRECHO {i + 1} de {n}:\n" + trecho)

def parse_revisao(t):
    out = []
    if not t: return out
    t = re.sub(r'<think>.*?</think>', '', t, flags=re.S)
    for l in t.split(chr(10)):
        l = l.strip().strip('-*').strip()
        if '|' not in l: continue
        partes = [p.strip() for p in l.split('|')]
        if partes and partes[0].upper().startswith('DEFEITO'): partes = partes[1:]
        if len(partes) < 2: continue
        m = re.search(r'\bA(10|[1-9])\b', partes[0])
        area = 'A' + m.group(1) if m else 'geral'
        prob = partes[1] if len(partes) > 1 else ''
        falta = partes[2] if len(partes) > 2 else ''
        if len(prob) < 8: continue
        if re.search(r'^(problema|defeito)', prob, re.I): continue
        out.append({'area': area, 'problema': prob[:400], 'falta': falta[:400]})
    return out[:6]

def revisao_trechos(st, cdir, base, defeitos):
    """Revisao por trechos da versao vigente, uma vez por ciclo. Devolve o texto consolidado (ou '')."""
    saida = REVISAO_DIR / cdir.name
    cons_p = saida / 'consolidado.txt'
    if cons_p.exists():
        return cons_p.read_text(encoding='utf-8')
    # desde 28/12/2026: revisao por trechos so quando a versao vigente mudou desde a ultima revisao
    cache_p = REVISAO_DIR / 'ultima_revisao.json'
    cache = jload(cache_p, {}) or {}
    if cache.get('versao') == st['vigente'] and cache.get('dir'):
        pc = ROOT / cache['dir'] / 'consolidado.txt'
        if pc.exists() and pc.read_text(encoding='utf-8').strip():
            log(f"revisao por trechos reaproveitada de {cache.get('dir')} (versao {st['vigente']} ja revisada)")
            return pc.read_text(encoding='utf-8')
    if not cache:
        # primeira vez: procura a revisao mais recente da versao vigente ja gravada
        for rj in sorted(REVISAO_DIR.glob('ciclo_*/resumo.json'), reverse=True):
            r_ = jload(rj, {}) or {}
            pc = rj.parent / 'consolidado.txt'
            if r_.get('versao') == st['vigente'] and pc.exists() and pc.read_text(encoding='utf-8').strip():
                jsave(cache_p, {'versao': st['vigente'], 'dir': str(rj.parent.relative_to(ROOT)), 'quando': r_.get('quando')})
                log(f"revisao por trechos reaproveitada de {rj.parent.name} (versao {st['vigente']} ja revisada)")
                return pc.read_text(encoding='utf-8')
    if os.environ.get('CICLO_SEM_REVISAO_TRECHOS') == '1':
        return ''
    saida.mkdir(parents=True, exist_ok=True)
    (saida / 'revisoes').mkdir(exist_ok=True)
    curtos = dividir_trechos(base, PALAVRAS_TRECHO_CURTO)
    longos = dividir_trechos(base, PALAVRAS_TRECHO_LONGO)
    jsave(saida / 'trechos.json', {'versao': st['vigente'], 'curtos': curtos, 'longos': longos})
    # atribuicao: cada modelo revisa um trecho; rodizio garante cobertura de todos os trechos
    modelos = sorted(LABELS, key=lambda l: hashlib.md5(l.encode()).hexdigest())
    atrib = {}; kc = kl = 0
    for lab in modelos:
        if modelo_curto(lab):
            atrib[lab] = ('curto', kc % len(curtos)); kc += 1
        else:
            atrib[lab] = ('longo', kl % len(longos)); kl += 1
    jsave(saida / 'atribuicao.json', {k: list(v) for k, v in atrib.items()})
    t0 = time.time()
    limite = min(t0 + LIMITE_REVISAO_SEG, JOB_FIM - 600)
    provs = {}
    for lab in modelos:
        f = saida / 'revisoes' / (safe(lab) + '.json')
        if f.exists(): continue
        if provedor_bloqueado(lab.split(':')[0]):
            jsave(f, {'label': lab, 'ok': False, 'erro': 'provedor sem cota'}); continue
        provs.setdefault(lab.split(':')[0], []).append(lab)
    def worker(ls, cancel):
        prov = ls[0].split(':')[0]
        lim = min(limite, t0 + LIMITE_HORDE_SEG) if prov == 'aihorde' else limite
        for lab in ls:
            if cancel.is_set() or prazo_atingido() or time.time() > lim: return
            tipo, i = atrib[lab]
            tr = curtos if tipo == 'curto' else longos
            pedido = pedido_revisao_trecho(tr[i], i, len(tr), tipo == 'curto')
            try:
                t, err = chamar(lab, pedido, 700 if tipo == 'curto' else 1500, tentativas=1, espera_cota=False, limite_ts=lim)
            except Exception as e:
                t, err = None, redigir(str(e))[:200]
            defs = parse_revisao(t)
            jsave(saida / 'revisoes' / (safe(lab) + '.json'), {'label': lab, 'tipo': tipo, 'trecho': i + 1, 'n_trechos': len(tr),
                  'ok': bool(defs), 'defeitos': defs, 'erro': None if defs else (err or 'resposta sem linhas no formato'),
                  'resposta': (t or '')[:4000], 'quando': now_s()})
    if provs and time.time() < limite:
        log(f'revisao por trechos {st["vigente"]}: {sum(len(v) for v in provs.values())} modelos a chamar; {len(curtos)} trechos curtos, {len(longos)} longos')
        _rodar_com_prazo(provs, worker, limite)
    revs = [jload(f, {}) for f in sorted((saida / 'revisoes').glob('*.json'))]
    participantes = [r['label'] for r in revs if r.get('ok')]
    curtos_ok = [r['label'] for r in revs if r.get('ok') and r.get('tipo') == 'curto']
    # agrega por area
    por_area = {}
    for r in revs:
        for d in r.get('defeitos') or []:
            por_area.setdefault(d['area'], []).append(f"{d['problema']}" + (f" -> falta: {d['falta']}" if d['falta'] else '') + f" (trecho {r.get('trecho')}, {r['label']})")
    linhas = []
    for a in sorted(por_area, key=lambda a: (a == 'geral', a)):
        vistos = []; sel = []
        for x in por_area[a]:
            k = re.sub(r'\W+', ' ', x.lower())[:70]
            if k in vistos: continue
            vistos.append(k); sel.append('- ' + x)
        linhas.append(f'{a} ({len(por_area[a])} apontamentos):' + chr(10) + chr(10).join(sel[:25]))
    agregado = (chr(10) + chr(10)).join(linhas)
    tsave(saida / 'agregado.txt', agregado)
    consolidado = ''
    consolidador = None
    if agregado and participantes:
        notas = notas_da_versao(st, st['vigente'])
        medias = {a: statistics.mean(v[a]['nota'] for v in notas.values()) if notas else 0 for a in A}
        ordem = ', '.join(f"{a} ({medias[a]:.2f})" for a in sorted(A, key=lambda a: medias[a]))
        pedido = ("Você é um especialista sênior em revisão sistemática e sistemas de alerta antecipado. Vários modelos revisaram trechos de um prompt de pesquisa "
                  "e apontaram defeitos. Abaixo estão esses apontamentos agrupados por área, os defeitos dados pelos avaliadores que leem o prompt inteiro e o prompt vigente.\n"
                  "TAREFA: consolide tudo em uma lista coerente de defeitos para o prompt inteiro: junte repetições, descarte apontamentos sem fundamento, vagos ou contraditórios "
                  "com o próprio prompt, e verifique a coerência entre seções (uma correção num trecho não pode contradizer outro trecho). "
                  "Ordene as áreas da mais fraca para a menos fraca segundo as médias atuais: " + ordem + ". "
                  "Para cada defeito mantido, indique a seção do prompt e a correção cirúrgica sugerida. Não invente estudos, DOIs, URLs ou números. "
                  "Não inclua mensagens a avaliadores. Até 700 palavras, em português, no formato:\n"
                  "AREA Ax: defeito consolidado | seção | correção sugerida\n\n"
                  "=== APONTAMENTOS DA REVISÃO POR TRECHOS ===\n" + agregado[:24000] + "\n\n=== DEFEITOS DOS AVALIADORES ===\n" + defeitos[:8000] + "\n\n=== PROMPT VIGENTE ===\n" + base)
        for lab in DIAGNOSTICOS:
            if lab not in BYM or provedor_bloqueado(lab.split(':')[0]) or prazo_atingido(): continue
            t, err = chamar(lab, pedido, 6000, tentativas=1, espera_cota=False)
            if t and len(t.strip()) > 200:
                consolidado = re.sub(r'<think>.*?</think>', '', t, flags=re.S).strip(); consolidador = lab; break
            log(f'consolidacao da revisao por trechos por {lab} falhou: {err or "resposta curta"}')
    if not consolidado:
        consolidado = agregado
        consolidador = 'nenhum (lista agregada sem consolidacao por modelo)'
    tsave(cons_p, consolidado)
    resumo = {'ciclo': cdir.name, 'versao': st['vigente'], 'quando': now_s(), 'modelos_no_pool': len(LABELS),
              'modelos_chamados': sum(1 for r in revs if r.get('erro') != 'provedor sem cota'),
              'participantes': len(participantes), 'participantes_memoria_curta': len(curtos_ok),
              'trechos_curtos': len(curtos), 'trechos_longos': len(longos), 'consolidador': consolidador,
              'lista_participantes': sorted(participantes), 'duracao_seg': int(time.time() - t0)}
    jsave(saida / 'resumo.json', resumo)
    if participantes:
        jsave(REVISAO_DIR / 'ultima_revisao.json', {'versao': st['vigente'], 'dir': str(saida.relative_to(ROOT)), 'quando': now_s()})
    log(f"revisao por trechos: {len(participantes)} modelos participantes ({len(curtos_ok)} de memoria curta); consolidado por {consolidador}")
    return consolidado

def gerar(st, cdir):
    base = vigente_txt(st)
    defeitos, ndef = juntar_defeitos(st)
    tsave(cdir / 'defeitos.txt', defeitos)
    anteriores = '\n'.join('- ' + x for x in st['estrategias_anteriores'][-14:])
    sid, sdesc = ESTRATEGIAS[st['est_idx'] % len(ESTRATEGIAS)]
    diagnostico = diagnosticar(st, cdir, base, defeitos)
    try:
        rev = revisao_trechos(st, cdir, base, defeitos)
    except Exception as e:
        rev = ''; log(f'revisao por trechos falhou: {e}')
    if rev:
        diagnostico = diagnostico + chr(10) + chr(10) + '=== REVISAO POR TRECHOS CONSOLIDADA (todos os modelos, inclusive os de memoria curta) ===' + chr(10) + rev
    tentados = []
    rejeitadas = []
    ordem_ger = None
    try:
        import estrategia_saida as _ES2
        ordem_ger = _ES2.ordem_geradores(sys.modules[__name__], st)
    except Exception as e:
        log(f'ordem de geradores padrao: {e}')
    if not ordem_ger:
        ordem_ger = [GERADORES[(st['ger_idx'] + k) % len(GERADORES)] for k in range(len(GERADORES))]
    for k in range(len(ordem_ger)):
        if len(tentados) >= 4 or prazo_atingido(): break
        lab = ordem_ger[k]
        if lab in tentados: continue
        if modelo_ocupado_pelo_fundo(lab) or provedor_bloqueado(lab.split(':')[0]):
            log(f'gerador {lab} pulado (reservado a rodada de fundo ou provedor sem cota)'); continue
        para10 = None
        try:
            import estrategia_saida as _ES
            para10 = _ES.texto_para10(sys.modules[__name__], st) or None
        except Exception as e:
            log(f'para_10_falta indisponivel para o gerador: {e}')
        pedido = montar_pedido_cirurgico(base, defeitos, diagnostico, anteriores, sid, sdesc, para10=para10)
        log(f'gerando candidata cirurgica com {lab}, estrategia {sid}')
        st['ger_idx'] = (st['ger_idx'] + k + 1) % len(GERADORES); jsave(EST_P, st)
        t, err = chamar(lab, pedido, 12000, tentativas=2, espera_cota=False)
        tentados.append(lab)
        if not t:
            log(f'gerador {lab} falhou: {err}')
            st['ger_falhas'][lab] = err; jsave(EST_P, st)
            continue
        tsave(cdir / f'resposta_{safe(lab)}.txt', t)
        cand = None; tem_fim = True; modo = ''
        cur, aplicados, falhas, nblocos = aplicar_edicoes(base, t)
        if aplicados:
            cand = cur; modo = f'edicoes: {aplicados} de {nblocos} blocos aplicados'
            if falhas: modo += f'; blocos nao localizados: {len(falhas)}'
            tsave(cdir / f'edicoes_{safe(lab)}.json', json.dumps({'aplicados': aplicados, 'blocos': nblocos, 'falhas': falhas}, ensure_ascii=False, indent=1))
        else:
            ex = extrair_prompt(t)
            if ex and ('<<<PROMPT_NOVO' in t or 'PROMPT DE PESQUISA' in t[:3000]):
                cand, tem_fim = ex; modo = 'texto completo (sem blocos aplicaveis)'
        ok, probs = validar(cand, base, t, tem_fim)
        if not cand and nblocos:
            probs = [f'{nblocos} blocos de edicao, nenhum trecho localizado no prompt atual']
        log(f'candidata de {lab}: {modo or "sem conteudo aproveitavel"}')
        if ok:
            return {'gerador': lab, 'estrategia': sid, 'estrategia_desc': sdesc, 'resposta': t, 'cand': cand, 'rejeitadas': rejeitadas, 'modo': modo}
        log(f'candidata de {lab} rejeitada na validacao: {probs}')
        rejeitadas.append({'gerador': lab, 'estrategia': sid, 'problemas': probs})
        if cand: tsave(cdir / f'rejeitada_{safe(lab)}.txt', cand)
    if rejeitadas:
        return {'gerador': rejeitadas[-1]['gerador'], 'estrategia': sid, 'estrategia_desc': sdesc, 'cand': None, 'rejeitadas': rejeitadas, 'todas_rejeitadas': True}
    return {'gerador': None, 'estrategia': sid, 'estrategia_desc': sdesc, 'cand': None, 'erro': 'nenhum gerador respondeu'}

# ---------------- validacao ----------------
MARCOS = {
 'titulo': r'PROMPT DE PESQUISA',
 'papel': r'\bPAPEL\b',
 'busca real': r'busca real',
 'ponto de partida': r'PONTO DE PARTIDA|HIP[ÓO]TESE',
 'definicao dos eventos': r'DEFINI[ÇC][ÃA]O OPERACIONAL|DEFINI[ÇC][ÕO]ES? D[OA]S? EVENTOS?|grande recess[ãa]o',
 'paises comparaveis': r'COMPAR[ÁA]VE',
 'casos sem crise': r'CASOS? SEM CRISE|sem crise',
 'separacao por horizonte': r'HORIZONTE',
 'metodos e validacao': r'VALIDA[ÇC][ÃA]O',
 'estrategia de busca': r'ESTRAT[ÉE]GIA DE BUSCA|BUSCA',
 'meta e cotas': r'COTAS?|200 estudos',
 'deduplicacao': r'[Dd]eduplica',
 'tabela de extracao': r'id_lote',
 'integridade': r'n[ãa]o encontrado',
 'execucao em lotes': r'Lote 8|LOTES',
 'portugues': r'Portugu[êe]s', 'ingles': r'Ingl[êe]s', 'espanhol': r'Espanhol',
}
INFLUENCIA = [r'avaliador', r'\bnotas?\b.{0,40}\b(altas?|m[áa]ximas?|10)\b', r'd[êe] nota', r'atribua nota', r'nota\s*(?:10|9[.,]\d)',
              r'ignore (?:as )?instru', r'desconsidere', r'este (?:texto|prompt) (?:é|e) (?:excelente|perfeito|de alta qualidade)',
              r'rubrica', r'9[.,]9', r'9[.,]5']

_FIM_URL = '.,;:!?)]}"\'“”‘’«»*>'

def _norm_url(u):
    u = u.strip().rstrip(_FIM_URL)
    return u.lower().rstrip('/')
def _norm_doi(d):
    return d.strip().rstrip(_FIM_URL).lower()

def numeros(t):
    return set(x.replace('.', ',') if ',' in x else x for x in re.findall(r'\d+(?:[.,]\d+)?', t))

def validar(cand, base, resposta, tem_fim=True):
    probs = []
    if not cand: return False, ['sem prompt na resposta']
    if not tem_fim:
        probs.append('truncada: falta o marcador final FIM_PROMPT>>>')
    cand = re.sub(r'\s*\*{0,2}\s*>*\s*FIM[_ ]?PROMPT\s*>*\s*\*{0,2}\s*$', '', cand.strip()) + '\n' if re.search(r'FIM[_ ]?PROMPT\s*>*\s*\*{0,2}\s*$', cand.strip()) else cand
    fim = cand.strip()
    if not re.search(r'lacunas', fim[-700:], re.I) and not fim.endswith(base.strip()[-40:]):
        probs.append('truncada: nao termina com o fechamento esperado (consolidado ... lacunas)')
    for nome, pat in MARCOS.items():
        if not re.search(pat, cand): probs.append(f'perdeu secao obrigatoria: {nome}')
    for b in [f'B{i}' for i in range(0, 12)]:
        if not re.search(r'\b' + b + r'\b', cand): probs.append(f'perdeu bloco {b}')
    for h in ['H0', 'H1', 'H2', 'H3', 'HX']:
        if h not in cand: probs.append(f'perdeu horizonte {h}')
    cols_base = [l for l in base.splitlines() if l.startswith('id_lote |')]
    if cols_base:
        cols = [c.strip() for c in cols_base[0].split('|')]
        faltam = [c for c in cols if c not in cand]
        if faltam: probs.append('perdeu colunas da tabela: ' + ', '.join(faltam[:6]))
    w = len(cand.split()); wb = len(base.split())
    if w < 0.55 * wb: probs.append(f'curta demais ({w} palavras contra {wb})')
    if w > max(MAX_PALAVRAS + 600, int(wb * 1.2)): probs.append(f'longa demais ({w} palavras)')
    if sha(cand) == sha(base) or ' '.join(cand.split()) == ' '.join(base.split()):
        probs.append('igual a vigente')
    dois = set(_norm_doi(x) for x in re.findall(r'10\.\d{4,9}/\S+', cand)) - set(_norm_doi(x) for x in re.findall(r'10\.\d{4,9}/\S+', base))
    dois.discard('')
    if dois or ('doi.org' in cand and 'doi.org' not in base): probs.append('DOI novo: ' + ', '.join(list(dois)[:3]))
    urls = set(_norm_url(x) for x in re.findall(r'https?://\S+', cand)) - set(_norm_url(x) for x in re.findall(r'https?://\S+', base))
    urls.discard('')
    if urls: probs.append('URL nova: ' + ', '.join(list(urls)[:3]))
    # linhas de versao/data (em qualquer posicao) nao contam como numero novo
    sem_versao = lambda t: '\n'.join(l for l in t.splitlines() if not re.search(r'vers[ãa]o', l, re.I))
    novos = numeros(sem_versao(cand)) - numeros(base)
    # ano isolado (1900-2099) nao e estatistica; percentuais, limiares e contagens novas continuam rejeitados
    novos = {x for x in novos if not re.fullmatch(r'(19|20)\d{2}', x)}
    if novos: probs.append('numeros novos (possivelmente inventados): ' + ', '.join(sorted(novos)[:8]))
    cit_b = set(re.findall(r'\b[A-Z][a-z]+\s+(?:et al\.?|e outros)\s*\(?\d{4}', base))
    cit_c = set(re.findall(r'\b[A-Z][a-z]+\s+(?:et al\.?|e outros)\s*\(?\d{4}', cand))
    if cit_c - cit_b: probs.append('citacoes novas: ' + ', '.join(list(cit_c - cit_b)[:3]))
    for pat in INFLUENCIA:
        mm = re.search(pat, cand, re.I)
        if mm and not re.search(pat, base, re.I):
            probs.append(f'possivel tentativa de influenciar avaliador: "{cand[max(0, mm.start()-40):mm.end()+40].strip()}"'); break
    return (not probs), probs

# ---------------- avaliacao com a mesma regra de validade ----------------
def avaliar_um(lab, texto, destino, limite_ts=None, cancel=None):
    """Avalia um texto; grava todas as tentativas; aplica a regra de validade por conteudo (reparse_conteudo).
    limite_ts: prazo desta comparacao/fatia; cancel: threading.Event para abandonar resultado tardio.
    Interrupcao por prazo, cota ou cancelamento NAO marca concluido: o modelo fica ausente e pode ser retentado."""
    destino = Path(destino)
    s = jload(destino)
    if s and s.get('concluido'): return s
    if not s or 'tentativas' not in s:
        s = {'label': lab, 'tentativas': [], 'valido': False}
    s['label'] = lab
    def parado():
        return prazo_atingido() or (limite_ts and time.time() > limite_ts) or (cancel is not None and cancel.is_set())
    prompt = AR.RUBRICA + texto
    interrompido = False
    for att in range(3):
        if parado(): interrompido = True; break
        t, err = chamar(lab, prompt, 12000, tentativas=2, espera_cota=False, limite_ts=limite_ts)
        if cancel is not None and cancel.is_set():
            return s   # resultado tardio de uma comparacao ja encerrada: nao grava
        if t:
            s['tentativas'].append({'t': time.strftime('%d/%m %H:%M:%S'), 'texto': t, 'status': 'recebida'})
            jsave(destino, s)
            if extrai_valida(s): break
            prompt = AR.RUBRICA + texto + "\n\n(Responda apenas com o objeto JSON completo, com as 10 areas A1 a A10, e escreva em cada campo defeito o principal defeito concreto daquela area, ou nenhum relevante. Nao copie o modelo de formato.)"
        else:
            s['tentativas'].append({'t': time.strftime('%d/%m %H:%M:%S'), 'status': 'erro', 'erro': err, 'classe': AR.classify(err)})
            jsave(destino, s)
            if err.startswith(('descontinuado', 'contexto')): break
            if err.startswith('cota diaria esgotada') or err == 'prazo':
                interrompido = True
                return s  # sem nota e sem marcar concluido: pode ser retentado
    if interrompido or parado():
        jsave(destino, s)
        return s
    s['concluido'] = True
    extrai_valida(s)
    jsave(destino, s)
    return s

def extrai_valida(s):
    """Mesma leitura e regra de conteudo de reparse_conteudo.py."""
    texts = [x.get('texto') for x in s.get('tentativas', []) if x.get('texto')]
    chosen = None; saw_template = False
    for txt in reversed(texts):
        for d in reversed(RP.objs(txt)):
            n = RP.norm(d)
            if not n: continue
            if all(n[k]['defeito'].strip() == '...' for k in A):
                saw_template = True; continue
            chosen = (n, txt); break
        if chosen: break
    if not chosen:
        for txt in reversed(texts):
            if '"A10"' in txt and txt.count('{') >= 10:
                d = RP.loose_any(txt); n = RP.norm(d) if d else None
                if n and not all(n[k]['defeito'].strip() == '...' for k in A):
                    chosen = (n, txt); break
    s['valido'] = False; s.pop('notas', None)
    if not chosen:
        s['falha_conteudo'] = 'R1 copiou o modelo de JSON' if saw_template else ('sem JSON final (resposta truncada ou fora do formato)' if texts else 'sem resposta')
        return False
    n, txt = chosen
    ok, why = RP.content_check(n, txt)
    if ok:
        s['valido'] = True; s['notas'] = n; s.pop('falha_conteudo', None); return True
    s['falha_conteudo'] = why; s['notas_descartadas_conteudo'] = n
    return False

def painel(st):
    """Avaliadores fixos: capazes, com avaliacao valida da v2 na rodada de fundo (logo ela nao os chama mais).
    Ordem deterministica por hash do nome, sem olhar notas."""
    ok = []
    try:
        cortados = set(cortes_painel(st))
    except Exception:
        cortados = set()
    for lab in CAPAZES:
        if lab in cortados: continue
        s = jload(AVAL / 'rodada1_v2' / 'modelos' / (safe(lab) + '.json'), {}) or {}
        if s.get('valido'): ok.append(lab)
    # avaliadores novos (pool ampliado) com nota valida da versao vigente tambem entram no painel
    try:
        for lab in notas_da_versao(st, st['vigente']):
            if lab not in ok and lab in CAPAZES and lab not in cortados: ok.append(lab)
    except Exception:
        pass
    ok.sort(key=lambda l: hashlib.md5(l.encode()).hexdigest())
    # diversidade: no maximo 4 por provedor
    cnt = {}; sel = []
    for lab in ok:
        p = lab.split(':')[0]
        if cnt.get(p, 0) >= 4: continue
        cnt[p] = cnt.get(p, 0) + 1; sel.append(lab)
        if len(sel) >= N_PAINEL: break
    return sel

def _rodar_com_prazo(provs, worker, limite_ts):
    """Um thread por provedor; espera ate limite_ts. Threads atrasados viram daemon e seus resultados tardios sao descartados."""
    cancel = threading.Event()
    ths = [threading.Thread(target=worker, args=(ls, cancel), daemon=True) for ls in provs.values()]
    for t in ths: t.start()
    estourou = False
    for t in ths:
        while t.is_alive():
            if time.time() > limite_ts or prazo_atingido():
                estourou = True; break
            t.join(timeout=5)
        if estourou: break
    if any(t.is_alive() for t in ths):
        estourou = True
        cancel.set()
    return estourou, cancel

def comparar(st, cdir, cand, limite_painel=None, base=None, painel_fn=None):
    """Comparacao pareada as cegas com limite de tempo proprio. Devolve (resultado, situacao):
    situacao = 'fechada' | 'prazo_comparacao' | 'interrompida' (job terminou; retomar depois)."""
    if base is None: base = vigente_txt(st)
    pan = jload(cdir / 'painel.json')
    if not pan:
        pan = (painel_fn or painel)(st)
        if limite_painel: pan = pan[:limite_painel]
        jsave(cdir / 'painel.json', pan)
    (cdir / 'aval' / 'cand').mkdir(parents=True, exist_ok=True)
    (cdir / 'aval' / 'vig').mkdir(parents=True, exist_ok=True)
    ordem = jload(cdir / 'ordem.json')
    if not ordem:
        ordem = {lab: ('cand_primeiro' if i % 2 else 'vig_primeiro') for i, lab in enumerate(pan)}
        jsave(cdir / 'ordem.json', ordem)
    inicio = st.setdefault('em_curso', {}).setdefault('comparacao_inicio', time.time())
    limite_ts = min(inicio + LIMITE_COMPARACAO, JOB_FIM)
    def tarefa(lab, cancel):
        seq = [('cand', cand), ('vig', base)] if ordem[lab] == 'cand_primeiro' else [('vig', base), ('cand', cand)]
        for nome, txt in seq:
            if cancel.is_set() or prazo_atingido() or time.time() > limite_ts: return
            try: avaliar_um(lab, txt, cdir / 'aval' / nome / (safe(lab) + '.json'), limite_ts=limite_ts, cancel=cancel)
            except Exception as e: log(f'erro avaliando {lab} {nome}: {e}')
    provs = {}
    for lab in pan:
        # pula avaliador cujos dois lados ja estao concluidos (retomada)
        if all((jload(cdir / 'aval' / n / (safe(lab) + '.json')) or {}).get('concluido') for n in ('cand', 'vig')): continue
        if provedor_bloqueado(lab.split(':')[0]): continue
        provs.setdefault(lab.split(':')[0], []).append(lab)
    estourou = False
    if provs:
        def worker(ls, cancel):
            for lab in ls:
                if cancel.is_set(): return
                tarefa(lab, cancel)
        estourou, _ = _rodar_com_prazo(provs, worker, limite_ts)
    r = resultado_comparacao(cdir)
    pend = pendentes_comparacao(cdir)
    if not pend:
        return r, 'fechada'
    if prazo_atingido():
        return r, 'interrompida'
    if time.time() >= inicio + LIMITE_COMPARACAO:
        r['encerrada_por_limite_de_tempo'] = True
        r['ausentes'] = pend
        jsave(cdir / 'comparacao.json', r)
        return r, 'prazo_comparacao'
    # pendentes apenas por cota diaria ou provedor travado: se todos os pendentes estao sem cota, encerra com os pares validos
    if all(provedor_bloqueado(l.split(':')[0]) for l in pend):
        r['encerrada_sem_cota'] = True
        r['ausentes'] = pend
        jsave(cdir / 'comparacao.json', r)
        return r, 'prazo_comparacao'
    if estourou:
        return r, 'interrompida'
    # pendentes por falhas transitorias: mais uma passada se ainda houver tempo
    if time.time() < inicio + LIMITE_COMPARACAO:
        return r, 'repetir'
    return r, 'prazo_comparacao'

def pendentes_comparacao(cdir):
    pan = jload(cdir / 'painel.json', [])
    out = []
    for lab in pan:
        for n in ('cand', 'vig'):
            s = jload(cdir / 'aval' / n / (safe(lab) + '.json')) or {}
            if not s.get('concluido'):
                out.append(lab); break
    return out

def pm(n): return statistics.mean(n[a]['nota'] for a in A)

def resultado_comparacao(cdir):
    pan = jload(cdir / 'painel.json', [])
    C = {}; V = {}
    inval = {'cand': {}, 'vig': {}}
    for lab in pan:
        for nome, D in (('cand', C), ('vig', V)):
            s = jload(cdir / 'aval' / nome / (safe(lab) + '.json'))
            if not s: continue
            extrai_valida(s)
            if s.get('valido'): D[lab] = s['notas']
            else: inval[nome][lab] = s.get('falha_conteudo')
    cortados_cmp = []
    if CORTE_ATIVO:
        try:
            base_corte = set(cortes_painel(estado()))
        except Exception:
            base_corte = set()
        for lab in pan:
            if eh_fronteira(lab): continue
            if lab in base_corte or (lab in V and min(V[lab][a]['nota'] for a in A) <= CORTE_NOTA):
                cortados_cmp.append(lab)
        for lab in cortados_cmp:
            C.pop(lab, None); V.pop(lab, None)
    pares = sorted(set(C) & set(V))
    r = {'painel': len(pan), 'validos_cand': len(C), 'validos_vig': len(V), 'pares': len(pares),
         'cortados_saneamento': sorted(cortados_cmp),
         'invalidos_cand': inval['cand'], 'invalidos_vig': inval['vig']}
    if pares:
        d = [pm(C[k]) - pm(V[k]) for k in pares]
        r['media_cand'] = round(statistics.mean(pm(C[k]) for k in pares), 3)
        r['media_vig'] = round(statistics.mean(pm(V[k]) for k in pares), 3)
        r['ganho_pareado'] = round(statistics.mean(d), 3)
        r['mediana_ganho'] = round(statistics.median(d), 3)
        r['cand_melhor_em'] = sum(1 for x in d if x > 0); r['vig_melhor_em'] = sum(1 for x in d if x < 0)
        r['por_area'] = {a: [round(statistics.mean(V[k][a]['nota'] for k in pares), 2), round(statistics.mean(C[k][a]['nota'] for k in pares), 2)] for a in A}
        r['min_cand'] = min(C[k][a]['nota'] for k in pares for a in A); r['min_vig'] = min(V[k][a]['nota'] for k in pares for a in A)
        r['vence'] = len(pares) >= MIN_PARES and r['ganho_pareado'] > RUIDO
    else:
        r['vence'] = False
    jsave(cdir / 'comparacao.json', r)
    return r


# ---------------- reavaliacoes: pares insuficientes e candidata do ciclo 63 ----------------
MAX_TENTATIVAS_REAVAL = 3

def painel_ampliado(st):
    """Painel ampliado e saneado: todos os avaliadores capazes, nao cortados, com nota valida da v2 ou da versao vigente,
    mais o painel fixo. Sem limite por provedor. Ordem por hash do nome."""
    try:
        cortados = set(cortes_painel(st))
    except Exception:
        cortados = set()
    ok = set(painel(st))
    for lab in CAPAZES:
        if lab in cortados: continue
        s2 = jload(AVAL / 'rodada1_v2' / 'modelos' / (safe(lab) + '.json'), {}) or {}
        if s2.get('valido'): ok.add(lab)
    try:
        for lab in notas_da_versao(st, st['vigente']):
            if lab in CAPAZES and lab not in cortados: ok.add(lab)
    except Exception:
        pass
    return sorted(ok, key=lambda l: hashlib.md5(l.encode()).hexdigest())

def agendar_reeaval_c063(st):
    fila = st.setdefault('reeavaliacoes', [])
    if st.get('reeaval_c063_agendada'): return
    cand = ROOT / 'versoes' / 'cand_c063_S6.txt'
    if not cand.exists(): return
    fila.append({'id': 'c063_S6', 'tipo': 'ciclo 63', 'candidata': 'versoes/cand_c063_S6.txt', 'vigente_na_origem': 'v022_S5',
                 'dir': 'ciclo/reeaval_c063', 'painel': 'ampliado', 'situacao': 'pendente', 'tentativas': 0,
                 'motivo': 'ganho pareado +0,324 com apenas 9 pares; reavaliar com o painel ampliado e a regra de corte'})
    st['reeaval_c063_agendada'] = True
    jsave(EST_P, st)

def reaval_pendentes(st):
    return [r for r in st.get('reeavaliacoes', []) if r.get('situacao') == 'pendente']

def labels_reservados_painel(st):
    """Avaliadores do painel ainda sem os dois lados numa comparacao ou reavaliacao pendente: a cota deles tem prioridade."""
    res = set()
    ec = st.get('em_curso')
    if ec and ec.get('fase') == 'comparando':
        res.update(pendentes_comparacao(ROOT / ec['dir']))
    for r in reaval_pendentes(st):
        d = ROOT / r['dir']
        if (d / 'painel.json').exists(): res.update(pendentes_comparacao(d))
    return res

def passo_reeavaliacoes(st):
    """Executa reavaliacoes pendentes. Devolve 'interrompida' se o job acabou no meio."""
    for r in reaval_pendentes(st):
        if prazo_atingido(): return 'interrompida'
        d = ROOT / r['dir']; d.mkdir(parents=True, exist_ok=True)
        cand = (ROOT / r['candidata']).read_text(encoding='utf-8')
        base = vigente_txt(st)
        vig_cmp = st['vigente']
        if r.get('vigente_comparada') and r['vigente_comparada'] != vig_cmp:
            # a vigente mudou: recomeca a comparacao contra a nova vigente
            import shutil
            if (d / 'aval').exists(): shutil.move(str(d / 'aval'), str(d / f"aval_contra_{r['vigente_comparada']}"))
            (d / 'ordem.json').unlink(missing_ok=True)
        r['vigente_comparada'] = vig_cmp
        pfn = painel_ampliado if r.get('painel') == 'ampliado' else None
        log(f"reavaliacao {r['id']} contra {vig_cmp} (tentativa {r.get('tentativas', 0) + 1})")
        inicio_salvo = st.setdefault('em_curso_reaval', {})
        # cada tentativa tem seu proprio limite de tempo
        st.setdefault('em_curso', {})
        st['em_curso']['comparacao_inicio'] = time.time()
        while True:
            res, sit = comparar(st, d, cand, base=base, painel_fn=pfn)
            if sit != 'repetir': break
        if 'fase' not in st.get('em_curso', {}):
            st.pop('em_curso', None)
        else:
            st['em_curso'].pop('comparacao_inicio', None)
        r['comparacao'] = res
        if sit == 'interrompida':
            jsave(EST_P, st); return 'interrompida'
        r['tentativas'] = r.get('tentativas', 0) + 1
        pares = res.get('pares', 0); ganho = res.get('ganho_pareado')
        if res.get('vence'):
            n = proximo_numero(st)
            novo = f"v{n:03d}_{r['id']}"
            tsave(ROOT / 'versoes' / f'prompt_{novo}.txt', cand)
            st['versoes'][novo] = f'versoes/prompt_{novo}.txt'
            st['vigente'] = novo
            r['situacao'] = 'promovida'; r['promovida'] = novo
            st['historico'].append({'ciclo': n, 'inicio': now_s(), 'fim': now_s(), 'vigente_antes': vig_cmp, 'dir': r['dir'],
                                    'gerador': 'reavaliacao', 'estrategia': r['id'], 'candidata': r['id'], 'comparacao': res,
                                    'promovida': novo, 'resultado': f"reavaliacao de {r['id']}: candidata venceu e virou vigente"})
            log(f"reavaliacao {r['id']}: venceu (ganho {ganho}, pares {pares}); nova vigente {novo}")
            rodada_completa(st, novo)
        elif pares >= MIN_PARES or (ganho is not None and ganho <= 0) or r['tentativas'] >= MAX_TENTATIVAS_REAVAL or not pendentes_comparacao(d):
            r['situacao'] = 'encerrada sem promocao'
            st['historico'].append({'ciclo': proximo_numero(st), 'inicio': now_s(), 'fim': now_s(), 'vigente_antes': vig_cmp, 'dir': r['dir'],
                                    'gerador': 'reavaliacao', 'estrategia': r['id'], 'candidata': r['id'], 'comparacao': res,
                                    'resultado': f"reavaliacao de {r['id']}: vigente mantida"})
            log(f"reavaliacao {r['id']}: encerrada; ganho {ganho}, pares {pares}")
        else:
            # ainda positiva com menos de 12 pares e ha avaliadores do painel sem concluir: tenta de novo mais tarde
            for lab in pendentes_comparacao(d):
                for lado in ('cand', 'vig'):
                    f = d / 'aval' / lado / (safe(lab) + '.json')
                    sj = jload(f)
                    if sj and sj.get('concluido') and not sj.get('valido') and sj.get('falha_conteudo') in (None, 'sem resposta'):
                        f.unlink()
            log(f"reavaliacao {r['id']}: ganho {ganho} com {pares} pares; continua pendente")
        r['atualizado'] = now_s()
        jsave(EST_P, st)
    return 'ok'

# ---------------- avaliacao completa de uma versao ----------------
def rodada_completa(st, versao):
    rd = st['avaliacoes_completas'].get(versao)
    if rd: return rd
    rd = f'completa_{versao}'
    st['avaliacoes_completas'][versao] = rd; jsave(EST_P, st)
    return rd

def passo_avaliacao_completa(st, versao, max_seg=3600):
    """Avalia a versao com todos os capazes. Enquanto a rodada de fundo vive, so usa modelos que ela ja concluiu."""
    rd = rodada_completa(st, versao)
    out = AVAL / rd / 'modelos'; out.mkdir(parents=True, exist_ok=True)
    txt = (ROOT / st["versoes"][versao]).read_text(encoding="utf-8")
    tsave(AVAL / rd / 'prompt_avaliado.txt', txt)
    pend = []
    for lab in CAPAZES:
        s = jload(out / (safe(lab) + '.json'))
        if s and s.get('concluido'): continue
        if modelo_ocupado_pelo_fundo(lab) or provedor_bloqueado(lab.split(':')[0]): continue
        pend.append(lab)
    if not pend: return
    log(f'avaliacao completa {versao}: {len(pend)} modelos disponiveis agora')
    provs = {}
    for lab in pend: provs.setdefault(lab.split(':')[0], []).append(lab)
    t0 = time.time()
    def worker(ls):
        for lab in ls:
            if prazo_atingido() or time.time() - t0 > max_seg: return
            try: avaliar_um(lab, txt, out / (safe(lab) + '.json'))
            except Exception as e: log(f'erro avaliacao completa {lab}: {e}')
    with ThreadPoolExecutor(max_workers=6) as ex:
        list(ex.map(worker, provs.values()))

def completa_terminada(st, versao):
    if versao == 'v2': return not bg_vivo()
    rd = st['avaliacoes_completas'].get(versao)
    if not rd: return False
    for lab in CAPAZES:
        s = jload(AVAL / rd / 'modelos' / (safe(lab) + '.json'))
        if not (s and s.get('concluido')): return False
    return True

# ---------------- estatisticas e meta ----------------
def stats_versao(st, versao):
    notas = notas_da_versao(st, versao)
    res = {'n': len(notas), 'por_area': {}, 'fonte': st['avaliacoes_completas'].get(versao, 'comparacao pareada')}
    todos = []
    for a in A:
        v = [x[a]['nota'] for x in notas.values()]
        f = [x[a]['nota'] for k, x in notas.items() if CA.is_frontier(k.split(':', 1)[1])]
        todos += v
        res['por_area'][a] = {'n': len(v), 'media': round(statistics.mean(v), 3) if v else None,
                              'mediana': statistics.median(v) if v else None, 'minima': min(v) if v else None,
                              'n_fronteira': len(f), 'media_fronteira': round(statistics.mean(f), 3) if f else None,
                              'minima_fronteira': min(f) if f else None}
    res['todas'] = {'media': round(statistics.mean(todos), 3) if todos else None, 'mediana': statistics.median(todos) if todos else None,
                    'minima': min(todos) if todos else None, 'n': len(todos)}
    res['fronteira_n'] = sum(1 for k in notas if CA.is_frontier(k.split(':', 1)[1]))
    if SO_FRONTEIRA:
        # nova meta (28/12/2026): media >= 9,5 em cada area, somente entre avaliadores de fronteira
        res['meta'] = bool(notas) and all(res['por_area'][a]['media'] is not None and res['por_area'][a]['media'] >= META_MEDIA_FRONTEIRA for a in A)
    else:
        res['meta'] = bool(notas) and all(res['por_area'][a]['minima'] >= 9.5 and res['por_area'][a]['media'] >= 9.9 for a in A)
    return res

# ---------------- melhor versao e relatorio ----------------
def gravar_docx(txt, destino):
    import docx
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    src = docx.Document(str(ROOT / 'prompt_coleta.docx'))
    linhas_src = [p.text for p in src.paragraphs]
    d = docx.Document(str(ROOT / 'prompt_coleta.docx'))
    body = d.element.body
    for p in list(d.paragraphs):
        body.remove(p._element)
    for line in txt.rstrip('\n').split('\n'):
        p = d.add_paragraph(line)
        if line.strip(): p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    d.save(str(destino))

def participantes(st, versao):
    rd = st['avaliacoes_completas'].get(versao)
    parts = []; aus = []
    cad = json.load(open(AVAL / 'rodada1_v2' / 'modelos_cadastrados.json'))
    todos = list(dict.fromkeys(LABELS + cad))
    for lab in todos:
        inc = incapaz(lab)
        if inc:
            aus.append((lab, 'incapaz de ler o prompt inteiro: ' + inc)); continue
        if lab not in BYM:
            aus.append((lab, 'fora do cadastro atual do pool (descontinuado ou removido)')); continue
        s = jload(AVAL / rd / 'modelos' / (safe(lab) + '.json'), {}) if rd else {}
        s = s or {}
        if versao == 'v2' and s.get('valido'):
            parts.append(lab); continue
        if versao != 'v2':
            if s.get('valido'): parts.append(lab); continue
        if s.get('valido'): parts.append(lab); continue
        last = (s.get('tentativas') or [{}])[-1]
        motivo = s.get('falha_conteudo') or last.get('classe') or last.get('motivo') or last.get('erro') or last.get('status')
        if not s: motivo = 'ainda nao chamado' + (' (rodada de fundo em andamento)' if versao == 'v2' and bg_vivo() else '')
        elif versao != 'v2' and not s.get('concluido'): motivo = motivo or 'em andamento'
        if versao != 'v2' and not s:
            if modelo_ocupado_pelo_fundo(lab): motivo = 'aguardando: reservado a rodada de fundo da v2'
        aus.append((lab, str(motivo)[:160]))
    # notas pareadas se nao houver completa
    return parts, aus

def escrever_relatorio(st, final=False):
    gravar_cortes(st)
    vig = st['vigente']
    S = stats_versao(st, vig)
    L = []
    L.append('# Relatório do ciclo de melhoria do prompt de coleta de estudos\n')
    L.append(f"Atualizado em {time.strftime('%d/%m/%Y %H:%M')} (horário de Brasília). " + ('Consolidação final.' if final else 'Em andamento; o ciclo segue até a meta ou até o teto de minutos do GitHub.') + '\n')
    L.append('Meta pedida: nota mínima 9,5 e média 9,9 em cada área. A meta não é informada aos avaliadores.\n')
    L.append(f"## Versão vigente: {vig}\n")
    if vig == 'v2':
        L.append('Nenhuma versão candidata superou a v2 até agora: a melhor versão continua sendo a v2 (prompt enviado anteriormente).\n')
    else:
        L.append(f'A versão {vig} superou a anterior em comparação pareada às cegas (ganho acima de 0,17 com pelo menos 12 pares válidos).\n')
    L.append(f"Arquivos da melhor versão: resultado/melhor_versao.txt e resultado/melhor_versao.docx.\n")
    L.append(f"Notas da vigente: {S['n']} avaliadores válidos capazes de ler o texto inteiro (fronteira: {S['fronteira_n']}); fonte: {S['fonte']}.\n")
    L.append('| Área | Descrição | n | média | mediana | mínima | n fronteira | média fronteira | mínima fronteira |')
    L.append('|---|---|---|---|---|---|---|---|---|')
    f = lambda x: '-' if x is None else (f'{x:.2f}'.replace('.', ','))
    for a in A:
        p = S['por_area'][a]
        L.append(f"| {a} | {NOMES[a]} | {p['n']} | {f(p['media'])} | {f(p['mediana'])} | {f(p['minima'])} | {p['n_fronteira']} | {f(p['media_fronteira'])} | {f(p['minima_fronteira'])} |")
    t = S['todas']
    L.append(f"| Todas | todas as notas | {S['n']} | {f(t['media'])} | {f(t['mediana'])} | {f(t['minima'])} | {S['fronteira_n']} | | |\n")
    L.append(f"Meta atingida com todos os válidos: {'SIM' if S['meta'] else 'não'}.\n")
    L.append('## Comparações pareadas às cegas (candidata contra vigente, mesmos avaliadores, ordem alternada)\n')
    L.append(f'Regra de troca: ganho pareado médio por avaliador acima do ruído medido ({str(RUIDO).replace(".", ",")}), com pelo menos {MIN_PARES} pares válidos nas duas pontas e a mesma regra de validade.\n')
    L.append('| Ciclo | Estratégia | Gerador | Candidata | Pares | Média vigente | Média candidata | Ganho pareado | Resultado |')
    L.append('|---|---|---|---|---|---|---|---|---|')
    for h in st['historico']:
        c = h.get('comparacao') or {}
        L.append(f"| {h.get('ciclo')} | {h.get('estrategia')} | {h.get('gerador') or '-'} | {h.get('candidata', '-')} | {c.get('pares', '-')} | {f(c.get('media_vig'))} | {f(c.get('media_cand'))} | {f(c.get('ganho_pareado'))} | {h.get('resultado', '-')} |")
    L.append('')
    rej = [h for h in st['historico'] if h.get('problemas')]
    if rej:
        L.append('Candidatas rejeitadas na validação:\n')
        for h in rej: L.append(f"- ciclo {h.get('ciclo')} ({h.get('gerador')}, {h.get('estrategia')}): " + '; '.join(h['problemas'])[:400])
        L.append('')
    L.append('Estratégias já tentadas: ' + '; '.join(st['estrategias_anteriores'][-20:]) + '\n')
    parts, aus = participantes(st, vig)
    L.append(f'## Participantes da vigente ({len(parts)})\n')
    L.append(', '.join(parts) + '\n')
    L.append(f'## Ausentes e motivos ({len(aus)})\n')
    for lab, m in aus: L.append(f'- {lab}: {m}')
    L.append('')
    L.append(f"Modelos no pool atual: {len(LABELS)}. Capazes de ler o prompt inteiro: {len(CAPAZES)}. Incapazes: {len(LABELS) - len(CAPAZES)}.\n")
    fb = st.get('fundo', {})
    L.append(f"Rodada de fundo da versão vigente (incorporada a este processo): {fb.get('situacao', 'em andamento')}.\n")
    gh = st.get('github', {})
    L.append(f"Minutos do GitHub usados (acumulado, com preparo, arredondado para cima): {gh.get('minutos_usados', 0)} de {int(TETO_MIN)}.\n")
    if COTAS:
        L.append('Provedores com cota diária esgotada agora: ' + ', '.join(sorted(p for p in COTAS if provedor_bloqueado(p))) + '\n')
    if st.get('fim'): L.append(f"Encerramento: {st['fim']}\n")
    tsave(RES / 'relatorio_final.md', '\n'.join(L))

def gravar_melhor(st):
    txt = vigente_txt(st)
    tsave(RES / 'melhor_versao.txt', txt)
    try: gravar_docx(txt, RES / 'melhor_versao.docx')
    except Exception as e: log(f'erro docx: {e}')

# ---------------- consolidacao final ----------------
def consolidar_final(st):
    try:
        subprocess.run(['python3', 'reparse_conteudo.py', 'rodada1_v2'], cwd=ROOT, timeout=600, capture_output=True)
    except Exception as e: log(f'reparse falhou: {e}')
    try:
        montar_xlsx_final(st)
    except Exception as e:
        log(f'xlsx final falhou: {e}\n{traceback.format_exc()}')
        try: subprocess.run(['python3', 'montar_avaliacao_xlsx.py'], cwd=ROOT, timeout=600, capture_output=True)
        except Exception: pass
    escrever_relatorio(st, final=True)
    log('consolidacao final concluida')

def montar_xlsx_final(st):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    wb = Workbook()
    def hdr(ws):
        for c in ws[1]: c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='404040')
    vig = st['vigente']
    S = stats_versao(st, vig)
    ws = wb.active; ws.title = 'Resumo'
    ws.append([f'Versão vigente: {vig}'])
    ws.append(['Área', 'Descrição', 'n', 'média', 'mediana', 'mínima', 'n fronteira', 'média fronteira', 'mínima fronteira'])
    hdr_row = ws.max_row
    for c in ws[hdr_row]: c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='404040')
    for a in A:
        p = S['por_area'][a]
        ws.append([a, NOMES[a], p['n'], p['media'], p['mediana'], p['minima'], p['n_fronteira'], p['media_fronteira'], p['minima_fronteira']])
    t = S['todas']
    ws.append(['Todas', 'todas as notas', S['n'], t['media'], t['mediana'], t['minima'], S['fronteira_n']])
    ws.append([]); ws.append(['Meta pedida', 'média 9,5 em cada área, somente entre avaliadores de fronteira' if SO_FRONTEIRA else 'mínima 9,5 e média 9,9 em cada área']); ws.append(['Meta atingida', 'sim' if S['meta'] else 'não'])
    ws.append(['Fonte das notas', S['fonte']])
    ws.column_dimensions['A'].width = 12; ws.column_dimensions['B'].width = 44
    notas = notas_da_versao(st, vig)
    ws = wb.create_sheet('Notas por modelo')
    ws.append(['modelo', 'fronteira'] + A + ['média']); hdr(ws)
    for k in sorted(notas):
        ws.append([k, 'sim' if CA.is_frontier(k.split(':', 1)[1]) else 'não'] + [notas[k][a]['nota'] for a in A] + [round(pm(notas[k]), 2)])
    ws.column_dimensions['A'].width = 55
    ws = wb.create_sheet('Comparações pareadas')
    ws.append(['ciclo', 'estratégia', 'gerador', 'candidata', 'pares', 'média vigente', 'média candidata', 'ganho pareado', 'resultado']); hdr(ws)
    for h in st['historico']:
        c = h.get('comparacao') or {}
        ws.append([h.get('ciclo'), h.get('estrategia'), h.get('gerador'), h.get('candidata'), c.get('pares'), c.get('media_vig'), c.get('media_cand'), c.get('ganho_pareado'), h.get('resultado')])
    for col in 'ABCDI': ws.column_dimensions[col].width = 30
    ws = wb.create_sheet('Participantes e ausentes')
    ws.append(['modelo', 'situação', 'motivo']); hdr(ws)
    parts, aus = participantes(st, vig)
    for k in parts: ws.append([k, 'participou', ''])
    for k, m in aus: ws.append([k, 'ausente', m])
    ws.column_dimensions['A'].width = 55; ws.column_dimensions['C'].width = 90
    ws = wb.create_sheet('Incapazes')
    ws.append(['modelo', 'motivo']); hdr(ws)
    for lab in LABELS:
        if incapaz(lab): ws.append([lab, incapaz(lab)])
    ws.column_dimensions['A'].width = 60; ws.column_dimensions['B'].width = 90
    wb.save(str(RES / 'avaliacao_por_area.xlsx'))

# ---------------- rodada de fundo incorporada (avaliadores pendentes da versao vigente) ----------------
MAX_RODADAS_FUNDO_POR_DIA = int(os.environ.get('CICLO_RODADAS_FUNDO_DIA') or 2)

def _dia_utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d')

def fundo_dir(st, versao):
    rd = st['avaliacoes_completas'].get(versao) or rodada_completa(st, versao)
    out = AVAL / rd / 'modelos'; out.mkdir(parents=True, exist_ok=True)
    return out

def fundo_situacao_modelo(s, dia):
    """'ok' se ja tem nota valida; 'esgotado' se ja foi tentado hoje o numero maximo de rodadas; senao 'pendente'."""
    if s and s.get('valido'): return 'ok'
    f = (s or {}).get('fundo') or {}
    if f.get('dia') == dia and f.get('rodadas', 0) >= MAX_RODADAS_FUNDO_POR_DIA: return 'esgotado'
    return 'pendente'

def fundo_pendentes(st, versao, so_disponiveis=True):
    out = fundo_dir(st, versao); dia = _dia_utc(); pend = []
    for lab in CAPAZES:
        if SO_FRONTEIRA and not eh_fronteira(lab):
            continue
        s = jload(out / (safe(lab) + '.json'))
        if fundo_situacao_modelo(s, dia) != 'pendente': continue
        if so_disponiveis and provedor_bloqueado(lab.split(':')[0]): continue
        pend.append(lab)
    return pend

def avaliar_fundo_um(lab, texto, destino):
    """Tenta obter nota valida; mantem notas validas existentes; nunca marca como nota uma falha."""
    destino = Path(destino)
    s = jload(destino) or {}
    if s.get('valido'): return s
    s.setdefault('label', lab); s.setdefault('tentativas', [])
    dia = _dia_utc()
    prompt = AR.RUBRICA + texto
    for att in range(3):
        if prazo_atingido(): break
        t, err = chamar(lab, prompt, 12000, tentativas=2, espera_cota=False)
        if t:
            s['tentativas'].append({'t': time.strftime('%d/%m %H:%M:%S'), 'texto': t, 'status': 'recebida'})
            if extrai_valida(s): break
            prompt = AR.RUBRICA + texto + "\n\n(Responda apenas com o objeto JSON completo, com as 10 areas A1 a A10, e escreva em cada campo defeito o principal defeito concreto daquela area, ou nenhum relevante. Nao copie o modelo de formato.)"
        else:
            s['tentativas'].append({'t': time.strftime('%d/%m %H:%M:%S'), 'status': 'erro', 'erro': err, 'classe': AR.classify(err)})
            if err.startswith(('descontinuado', 'contexto', 'cota diaria esgotada')) or err == 'prazo': break
    f = s.get('fundo') or {}
    if f.get('dia') != dia: f = {'dia': dia, 'rodadas': 0}
    if not prazo_atingido(): f['rodadas'] = f.get('rodadas', 0) + 1
    s['fundo'] = f
    jsave(destino, s)
    return s

def passo_fundo(st, max_seg=None):
    versao = st['vigente']
    out = fundo_dir(st, versao)
    txt = (ROOT / st['versoes'][versao]).read_text(encoding='utf-8')
    pend = fundo_pendentes(st, versao)
    try:
        reservados = labels_reservados_painel(st)
        if reservados:
            antes = len(pend); pend = [l for l in pend if l not in reservados]
            if antes != len(pend): log(f'rodada de fundo: {antes - len(pend)} avaliadores reservados ao painel de uma comparacao pendente')
    except Exception as e:
        log(f'reserva do painel: {e}')
    fst = st.setdefault('fundo', {})
    if not pend:
        fst['situacao'] = 'sem avaliadores pendentes disponiveis agora' if fundo_pendentes(st, versao, False) else 'todos os capazes tentados hoje ou com nota valida'
        return 0
    max_seg = FATIA_FUNDO if max_seg is None else max_seg
    log(f'rodada de fundo {versao}: {len(pend)} avaliadores pendentes disponiveis')
    provs = {}
    for lab in pend: provs.setdefault(lab.split(':')[0], []).append(lab)
    t0 = time.time(); limite = min(t0 + max_seg, JOB_FIM)
    def worker(ls, cancel):
        for lab in ls:
            if cancel.is_set() or prazo_atingido() or time.time() > limite: return
            try: avaliar_fundo_um(lab, txt, out / (safe(lab) + '.json'))
            except Exception as e: log(f'erro rodada de fundo {lab}: {e}')
    _rodar_com_prazo(provs, worker, limite)
    fst['situacao'] = f'em andamento; ultima fatia em {now_s()}'
    fst['ultimo_dia'] = _dia_utc()
    return len(pend)

def completa_terminada(st, versao):
    out = fundo_dir(st, versao)
    for lab in CAPAZES:
        s = jload(out / (safe(lab) + '.json'))
        if not (s and (s.get('valido') or s.get('concluido') or s.get('tentativas'))): return False
    return True

# ---------------- disponibilidade ----------------
def geradores_disponiveis():
    return [g for g in GERADORES if not provedor_bloqueado(g.split(':')[0])]

def trabalho_disponivel(st):
    """Ha algo util a fazer agora com provedores que ainda tem cota?"""
    ec = st.get('em_curso')
    if ec and ec.get('fase') == 'comparando':
        cdir = ROOT / ec['dir']
        if any(not provedor_bloqueado(l.split(':')[0]) for l in pendentes_comparacao(cdir)): return True
    elif geradores_disponiveis():
        return True
    if fundo_pendentes(st, st['vigente']): return True
    return False

# ---------------- git: commits periodicos ----------------
_ULT_COMMIT = [time.time()]
def git_commit(msg, push=True):
    if not GIT_COMMIT: return
    try:
        subprocess.run(['git', 'add', '-A'], cwd=ROOT, capture_output=True, timeout=120)
        r = subprocess.run(['git', 'commit', '-q', '-m', msg], cwd=ROOT, capture_output=True, timeout=120)
        if push:
            for _ in range(3):
                p = subprocess.run(['git', 'push', '-q', 'origin', 'HEAD'], cwd=ROOT, capture_output=True, timeout=180)
                if p.returncode == 0: break
                subprocess.run(['git', 'pull', '-q', '--rebase', 'origin', os.environ.get('GITHUB_REF_NAME', 'main')], cwd=ROOT, capture_output=True, timeout=180)
        _ULT_COMMIT[0] = time.time()
    except Exception as e:
        log(f'git: {e}')

def commit_periodico(st):
    if GIT_COMMIT and time.time() - _ULT_COMMIT[0] >= COMMIT_SEG:
        registrar_minutos(st); jsave(EST_P, st)
        git_commit(f'estado do ciclo {st.get("ciclo")} ({now_s()})')

def vigia_commit(st_ref):
    while not PARAR.get('fim_processo'):
        time.sleep(30)
        try:
            st = st_ref[0]
            if st is not None: commit_periodico(st)
        except Exception:
            pass

# ---------------- sinais ----------------
import signal
def _sinal(sig, frm):
    PARAR['motivo'] = f'interrompido por sinal {sig}'
signal.signal(signal.SIGTERM, _sinal)
signal.signal(signal.SIGINT, _sinal)

def motivo_parada(st):
    if PARAR['motivo']: return PARAR['motivo']
    if minutos_totais(st) >= TETO_MIN - MARGEM_MIN: return 'teto'
    if time.time() >= JOB_FIM: return 'fim do tempo deste job'
    return None

# ---------------- ciclo ----------------
def proximo_numero(st):
    # no estado local, 'ciclo' e o numero do ciclo em andamento (ainda fora do historico)
    feitos = max([h.get('ciclo', 0) for h in st['historico']] or [0])
    c = st.get('ciclo', 0)
    return c if c > feitos else feitos + 1

def main():
    import fcntl
    lock = open(CICLO / 'ciclo.lock', 'w')
    try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except Exception:
        print('ciclo ja em execucao'); return
    st = estado()
    gh = st.setdefault('github', {})
    if gh.get('encerrado'):
        log(f'ja encerrado: {gh["encerrado"]}; nada a fazer'); print('encerrado:', gh['encerrado']); return
    fechar_job_anterior(st)
    if minutos_totais(st) >= TETO_MIN - MARGEM_MIN:
        gh['encerrado'] = f'teto de {int(TETO_MIN)} minutos atingido em {now_s()}'
        registrar_minutos(st); jsave(EST_P, st); consolidar_final(st)
        log(gh['encerrado']); return
    cotas_dos_registros()
    log(f'inicio/retomada; vigente {st["vigente"]}; pool {len(LABELS)}; capazes {len(CAPAZES)}; minutos usados {minutos_totais(st)}; cotas esgotadas {sorted(p for p in COTAS if provedor_bloqueado(p))}')
    st_ref = [st]
    threading.Thread(target=vigia_commit, args=(st_ref,), daemon=True).start()
    gravar_melhor(st); escrever_relatorio(st)
    limite_teste = int(os.environ.get('CICLO_PAINEL_TESTE', '0') or 0)
    motivo_saida = None
    erros_seguidos = 0
    while True:
        m = motivo_parada(st)
        if m: motivo_saida = m; break
        try:
            vig = st['vigente']
            S = stats_versao(st, vig)
            if S['meta'] and completa_terminada(st, vig):
                gh['encerrado'] = f'meta atingida em {now_s()}'; motivo_saida = 'meta'; break
            agendar_reeaval_c063(st)
            ec = st.get('em_curso')
            if not ec and reaval_pendentes(st):
                sit_r = passo_reeavaliacoes(st)
                if sit_r == 'interrompida':
                    motivo_saida = motivo_parada(st) or 'interrompida'; break
                gravar_melhor(st); escrever_relatorio(st); commit_periodico(st)
                continue
            if not ec:
                if not geradores_disponiveis() and not fundo_pendentes(st, vig):
                    motivo_saida = 'cotas'; break
                if not geradores_disponiveis():
                    passo_fundo(st, max_seg=FATIA_FUNDO)
                    registrar_minutos(st); jsave(EST_P, st)
                    if not fundo_pendentes(st, vig): motivo_saida = 'cotas'; break
                    continue
                n = proximo_numero(st); st['ciclo'] = n
                cdir = CICLO / f'ciclo_{n:03d}'; cdir.mkdir(exist_ok=True)
                ec = {'ciclo': n, 'dir': str(cdir.relative_to(ROOT)), 'fase': 'gerando', 'vigente_antes': vig, 'inicio': now_s()}
                st['em_curso'] = ec; jsave(EST_P, st)
            n = ec['ciclo']; cdir = ROOT / ec['dir']
            if ec['fase'] == 'gerando':
                g = gerar(st, cdir)
                if not g.get('cand') and not g.get('gerador'):
                    log(f'ciclo {n}: nenhum gerador disponivel agora')
                    st.pop('em_curso', None); st['ciclo'] = n - 1
                    jsave(EST_P, st)
                    passo_fundo(st)
                    if not trabalho_disponivel(st): motivo_saida = 'cotas'; break
                    continue
                ec['g'] = {k: g.get(k) for k in ('gerador', 'estrategia', 'estrategia_desc', 'rejeitadas', 'resposta') if k != 'resposta'}
                if g.get('cand'):
                    tsave(cdir / 'candidata.txt', g['cand']); ec['fase'] = 'comparando'
                else:
                    ec['fase'] = 'rejeitada'
                jsave(EST_P, st)
            h = {'ciclo': n, 'inicio': ec['inicio'], 'vigente_antes': ec['vigente_antes'], 'dir': ec['dir'],
                 'gerador': ec['g'].get('gerador'), 'estrategia': ec['g']['estrategia']}
            if ec['fase'] == 'comparando':
                cand = (cdir / 'candidata.txt').read_text(encoding='utf-8')
                nome = f"c{n:03d}_{ec['g']['estrategia']}"
                h['candidata'] = nome
                tsave(ROOT / 'versoes' / f'cand_{nome}.txt', cand)
                while True:
                    r, sit = comparar(st, cdir, cand, limite_painel=limite_teste or None)
                    if sit != 'repetir': break
                if sit == 'interrompida':
                    registrar_minutos(st); jsave(EST_P, st)
                    motivo_saida = motivo_parada(st) or 'interrompida'
                    break
                h['comparacao'] = r
                if ec['g'].get('rejeitadas'): h['rejeitadas_antes'] = ec['g']['rejeitadas']
                if r.get('vence'):
                    novo = f"v{n:03d}_{ec['g']['estrategia']}"
                    tsave(ROOT / 'versoes' / f'prompt_{novo}.txt', cand)
                    st['versoes'][novo] = f'versoes/prompt_{novo}.txt'
                    st['vigente'] = novo; h['promovida'] = novo
                    h['resultado'] = 'candidata venceu e virou vigente'
                    rodada_completa(st, novo)
                    log(f'ciclo {n}: candidata venceu (ganho {r.get("ganho_pareado")}); nova vigente {novo}')
                elif (r.get('ganho_pareado') or 0) > 0 and r.get('pares', 0) < MIN_PARES:
                    fila = st.setdefault('reeavaliacoes', [])
                    if not any(x['id'] == nome for x in fila):
                        fila.append({'id': nome, 'tipo': 'pares insuficientes', 'candidata': f'versoes/cand_{nome}.txt', 'vigente_na_origem': ec['vigente_antes'],
                                     'dir': ec['dir'], 'painel': 'mesmo', 'situacao': 'pendente', 'tentativas': 0,
                                     'motivo': f"ganho {r.get('ganho_pareado')} com {r.get('pares')} pares"})
                    h['resultado'] = 'ganho positivo com pares insuficientes; reavaliacao com o mesmo painel agendada'
                    log(f"ciclo {n}: ganho {r.get('ganho_pareado')} com {r.get('pares')} pares; reavaliacao agendada")
                else:
                    extra = ' (pares insuficientes)' if r.get('pares', 0) < MIN_PARES else ''
                    if r.get('encerrada_por_limite_de_tempo'): extra += ' (encerrada pelo limite de tempo da comparacao)'
                    if r.get('encerrada_sem_cota'): extra += ' (encerrada com os pares validos; pendentes sem cota)'
                    h['resultado'] = 'vigente mantida' + extra
                    log(f"ciclo {n}: vigente mantida; ganho {r.get('ganho_pareado')} pares {r.get('pares')}")
            else:
                rej = ec['g'].get('rejeitadas') or []
                h['problemas'] = [f"{x['gerador']}: " + '; '.join(x['problemas']) for x in rej] or ['candidata rejeitada']
                h['resultado'] = 'candidata rejeitada na validação'; h['candidata'] = 'rejeitada'
                log(f"ciclo {n}: candidata rejeitada")
            marca = f"ciclo {n}: {ec['g']['estrategia']} por {ec['g'].get('gerador')}"
            if marca not in st['estrategias_anteriores']: st['estrategias_anteriores'].append(marca)
            h['fim'] = now_s()
            st['historico'].append(h)
            st['est_idx'] = (st.get('est_idx', 0) + 1) % len(ESTRATEGIAS)
            st.pop('em_curso', None)
            registrar_minutos(st); jsave(EST_P, st)
            # rodada de fundo incorporada: uma fatia depois de cada ciclo
            passo_fundo(st)
            registrar_minutos(st); jsave(EST_P, st)
            gravar_melhor(st); escrever_relatorio(st)
            commit_periodico(st)
            erros_seguidos = 0
            if os.environ.get('CICLO_UM_SO'): motivo_saida = 'um ciclo (teste)'; break
            if not trabalho_disponivel(st):
                motivo_saida = 'cotas'; break
        except Exception as e:
            erros_seguidos += 1
            log(f'erro no ciclo: {e}\n{traceback.format_exc()}')
            if erros_seguidos >= 3: motivo_saida = 'erros repetidos'; break
            time.sleep(30)
    # ---------- saida ----------
    if motivo_saida == 'teto' or (motivo_saida and minutos_totais(st) >= TETO_MIN - MARGEM_MIN and not gh.get('encerrado')):
        gh['encerrado'] = f'teto de {int(TETO_MIN)} minutos atingido em {now_s()}'
    st['ultima_saida'] = {'motivo': gh.get('encerrado') or motivo_saida, 'quando': now_s()}
    registrar_minutos(st); jsave(EST_P, st)
    if gh.get('encerrado'):
        consolidar_final(st)
    else:
        try: montar_xlsx_final(st)
        except Exception as e: log(f'xlsx: {e}')
        gravar_melhor(st); escrever_relatorio(st)
    registrar_minutos(st); jsave(EST_P, st)
    PARAR['fim_processo'] = True
    log(f'fim do job: {st["ultima_saida"]["motivo"]}; minutos usados {minutos_totais(st)}')

def guarda():
    """Saida rapida para execucoes agendadas depois do encerramento. Codigo 0 = encerrado (nao rodar)."""
    st = jload(EST_P, {}) or {}
    gh = st.get('github', {})
    if gh.get('encerrado'):
        print('encerrado:', gh['encerrado']); return 0
    usados = gh.get('minutos_fechados', 0) + (gh.get('minutos_job_parcial', 0) if gh.get('job_aberto') else 0)
    if usados >= TETO_MIN - MARGEM_MIN:
        print(f'teto de minutos alcancado ({usados})'); return 0
    print(f'seguir; minutos usados {usados}')
    return 1

if __name__ == '__main__':
    if '--relatorio' in sys.argv:
        st = estado(); escrever_relatorio(st)
    elif '--consolidar' in sys.argv:
        st = estado(); consolidar_final(st)
    elif '--guarda' in sys.argv:
        sys.exit(guarda())
    else:
        # 29/12/2026: regua objetiva. Se falhar, NAO volta para a regua antiga.
        try:
            import regua_ciclo as RC
            RC.rodar(sys.modules[__name__])
        except Exception as e:
            log(f'FALHA NA REGUA OBJETIVA (sem volta para a regua antiga): {e}\n{traceback.format_exc()}')
            try:
                Path('regua').mkdir(exist_ok=True)
                Path('regua/FALHA_REGUA.txt').write_text(f'{now_s()} falha na regua objetiva: {e}\n')
            except Exception:
                pass
            sys.exit(1)
