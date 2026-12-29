#!/usr/bin/env python3
"""Ciclo com a REGUA OBJETIVA (checklist congelado), decisao do usuario em 29/12/2026. Somente IAs gratuitas.
Estado proprio em ciclo/regua/estado_regua.json; resultados em regua/avaliacoes/. Os resultados da regua antiga
ficam intactos e nunca se misturam com os novos. Se este modulo falhar, o ciclo NAO volta para a regua antiga."""
import json, os, re, time, math, hashlib, statistics, unicodedata, threading, traceback
from pathlib import Path

REGUA_P = Path('regua/exigencias_v1.json')
RDIR = Path('regua/avaliacoes')
EST_R = Path('ciclo/regua/estado_regua.json')
GRUPOS = [['A1', 'A2'], ['A3', 'A4'], ['A5', 'A6'], ['A7', 'A8'], ['A9', 'A10']]
MAX_NAO_VERIF = 0.30   # avaliador com mais citacoes inexistentes que isso nao conta
MAX_REPETE = 15        # mesma citacao usada em mais exigencias que isso nao conta
MIN_FRONTEIRA_META = 6    # juri: 6 familias de modelo diferentes (decisao do usuario em 29/12/2026)
PARES_ALVO = 6
PARES_MAX = 12
CORTE_PARES = 6
T95 = {5: 2.57, 6: 2.45, 7: 2.36, 8: 2.31, 9: 2.26, 10: 2.23, 11: 2.20}   # t de Student por graus de liberdade
MAX_FATIAS = 6
FATIA_SEG = 2700
CRESC_MAX = 250
CALIB = ['v082_MATRIZ', 'v022_S5', 'v2']
CAP_ROT = 4
ASPAS = ''.join(chr(c) for c in (42, 95, 96, 34, 0x201c, 0x201d, 0x2018, 0x2019, 39, 0xab, 0xbb))

def _norm(t):
    t = re.sub(r'\\u([0-9a-fA-F]{4})', lambda m: chr(int(m.group(1), 16)), t or '')
    t = t.replace('\\"', '"').replace('\\n', ' ')
    t = unicodedata.normalize('NFKD', t or '')
    t = ''.join(c for c in t if not unicodedata.combining(c)).lower()
    t = ''.join(c for c in t if c not in ASPAS)
    t = re.sub(r'\s+', ' ', t)
    return t.strip()

def carregar_regua(C):
    d = json.loads((C.ROOT / REGUA_P).read_text(encoding='utf-8'))
    canon = json.dumps(d['areas'], ensure_ascii=False, sort_keys=True, separators=(',', ':'))
    h = hashlib.sha256(canon.encode()).hexdigest()
    if h != d.get('sha256'):
        raise RuntimeError('regua alterada: hash do checklist nao confere')
    return d, h

def estado_r(C, h):
    EST = C.ROOT / EST_R
    EST.parent.mkdir(parents=True, exist_ok=True)
    st = C.jload(EST)
    if st:
        return st
    base = C.estado()
    st = {'regua': 'exigencias_v1', 'hash': h, 'vigente': base['vigente'],
          'versoes': dict(base['versoes']), 'historico': [], 'ciclo': 0, 'inicio': C.now_s(),
          'calibracao': {'situacao': 'pendente'}, 'area_tentativas': [], 'obs': 'estado separado da regua objetiva'}
    C.jsave(EST, st)
    return st

def salvar(C, st):
    C.jsave(C.ROOT / EST_R, st)

def txt_versao(C, st, v):
    return (C.ROOT / st['versoes'][v]).read_text(encoding='utf-8')

def pedido(regua, texto, grupo):
    L = []
    for a in grupo:
        L.append(f'{a}:')
        for it in regua['areas'][a]:
            L.append(f"  {it['id']} {it['exigencia']}")
    return ("Você é um verificador rigoroso. Abaixo está um TEXTO (um prompt de pesquisa) e uma LISTA FIXA de exigências.\n"
            "Para CADA exigência da lista, verifique se o texto a cumpre de fato, com conteúdo real e operacional, e responda:\n"
            "- ATENDIDA: o texto cumpre a exigência de forma clara e operacional.\n"
            "- PARCIAL: o texto cumpre só em parte, de forma vaga ou incompleta.\n"
            "- AUSENTE: o texto não cumpre a exigência.\n"
            "Para ATENDIDA e PARCIAL, copie uma citação literal curta (entre 5 e 40 palavras) do trecho do texto que comprova isso. "
            "A citação precisa existir no texto, palavra por palavra. Para AUSENTE, deixe a citação vazia.\n"
            "Uma seção final de resumo ou matriz que apenas diz que uma área é atendida não comprova a exigência: cite o trecho onde o conteúdo está.\n"
            "Responda SOMENTE com um objeto JSON, sem markdown, no formato:\n"
            '{"A1.01": {"status": "ATENDIDA", "citacao": "..."}, "A1.02": {"status": "AUSENTE", "citacao": ""}}\n'
            "Inclua todas as exigências da lista.\n\n"
            "=== LISTA DE EXIGÊNCIAS ===\n" + '\n'.join(L) + "\n\n=== TEXTO ===\n" + texto)

def _status(v):
    v = _norm(str(v or '')).upper()
    if v.startswith('ATEND'): return 'ATENDIDA'
    if v.startswith('PARC'): return 'PARCIAL'
    if v.startswith('AUS') or v.startswith('NAO') or v.startswith('ABSENT'): return 'AUSENTE'
    return None

ID = r'(A(?:10|[1-9])\.\d{2})'

def ler_resposta(t, ids):
    out = {}
    if not t:
        return out
    t2 = re.sub(r'<think>.*?</think>', '', t, flags=re.S)
    for m in re.finditer(r'"' + ID + r'"\s*:\s*\{([^{}]*)\}', t2):
        k = m.group(1)
        if k not in ids: continue
        corpo = m.group(2)
        ms = re.search(r'"(?:status|estado)"\s*:\s*"([^"]*)"', corpo)
        mc = re.search(r'"(?:citacao|citação|evidencia|quote)"\s*:\s*"(.*?)"\s*(?:,|$)', corpo, re.S)
        s = _status(ms.group(1)) if ms else None
        if s:
            out[k] = (s, mc.group(1) if mc else '')
    for m in re.finditer(r'"' + ID + r'"\s*:\s*"([^"]*)"', t2):
        k = m.group(1); s = _status(m.group(2))
        if k in ids and s and k not in out:
            out[k] = (s, '')
    for l in t2.split('\n'):
        m = re.match(r'\s*[\|\-\*\d\.\)]*\s*' + ID + r'\s*[\|:\-]\s*([A-Za-zÀ-ú]+)\s*(?:\|\s*(.*))?', l)
        if m and m.group(1) in ids and m.group(1) not in out:
            s = _status(m.group(2))
            if s:
                out[m.group(1)] = (s, (m.group(3) or '').strip())
    return out

def verificar(C, itens, texto):
    corpo = texto
    matriz = ''
    i = texto.lower().find('matriz de conformidade')
    if i >= 0:
        corpo = texto[:i]; matriz = texto[i:]
    nc, nm = _norm(corpo), _norm(matriz)
    res = {}
    for k, (s, cit) in itens.items():
        r = {'status': s, 'citacao': cit, 'verificado': True}
        if s in ('ATENDIDA', 'PARCIAL'):
            q = _norm(re.sub(r'[\[\(]\s*(?:\.\.\.|…)\s*[\]\)]', '...', cit or '')).strip(' .')
            frags = [f.strip(' .') for f in re.split(r'\.\.\.|…', q)]
            frags = [f for f in frags if len(f) >= 15]
            if len(q) < 15 or not frags:
                r.update(status='AUSENTE', verificado=False, motivo='citacao ausente ou curta demais')
            elif all(f in nc for f in frags):
                pass
            elif all(f in nc or f in nm for f in frags):
                r.update(status='AUSENTE', verificado=False, motivo='citacao apenas na matriz de conformidade')
            else:
                r.update(status='AUSENTE', verificado=False, motivo='citacao nao encontrada no texto')
        res[k] = r
    return res

def notas_de(regua, verif):
    notas = {}
    for a in regua['areas']:
        ids = [it['id'] for it in regua['areas'][a]]
        pts = sum(1.0 if verif[k]['status'] == 'ATENDIDA' else 0.5 if verif[k]['status'] == 'PARCIAL' else 0.0 for k in ids)
        notas[a] = round(10 * pts / len(ids), 3)
    return notas

def avaliar(C, regua, h, lab, versao, texto, destino, limite_ts=None):
    destino = Path(destino)
    s = C.jload(destino) or {'label': lab, 'versao': versao, 'hash': h, 'grupos': {}}
    if s.get('hash') != h:
        s = {'label': lab, 'versao': versao, 'hash': h, 'grupos': {}}
    if s.get('completo'):
        return s
    def lidos_ate_agora():
        t = {}
        for g in s['grupos'].values():
            for k, v in (g.get('itens') or {}).items():
                t.setdefault(k, tuple(v))
        return t
    for g in GRUPOS:
        chave = '+'.join(g)
        ids = [it['id'] for a in g for it in regua['areas'][a]]
        ja = lidos_ate_agora()
        if all(k in ja for k in ids):
            continue
        if C.prazo_atingido() or (limite_ts and time.time() > limite_ts):
            break
        gs = s['grupos'].get(chave) or {}
        if C.provedor_bloqueado(lab.split(':')[0]):
            gs['erro'] = 'provedor sem cota'; s['grupos'][chave] = gs; break
        melhor = {k: ja[k] for k in ids if k in ja}
        falhou = False
        for tent in range(2):
            t, err = C.chamar(lab, pedido(regua, texto, g), 16000, tentativas=1, espera_cota=False, limite_ts=limite_ts)
            if not t:
                gs['erro'] = err; falhou = True
                if (err or '').startswith(('cota', 'descontinuado', 'contexto')) or err == 'prazo':
                    break
                if tent == 0 and '429' in (err or ''):
                    time.sleep(65)
                continue
            falhou = False
            lidos = ler_resposta(t, set(ids))
            if not lidos:
                gs['amostra'] = t[:200] + ' [...] ' + t[-200:]
            melhor.update(lidos)
            if all(k in melhor for k in ids):
                gs.pop('erro', None); gs.pop('amostra', None)
                break
        gs['itens'] = {k: list(v) for k, v in melhor.items()}
        gs['completo'] = all(k in melhor for k in ids)
        gs['quando'] = C.now_s()
        s['grupos'][chave] = gs
        C.jsave(destino, s)
        if falhou:
            break
    todos = lidos_ate_agora()
    ids_all = [it['id'] for a in regua['areas'] for it in regua['areas'][a]]
    if all(k in todos for k in ids_all):
        ver = verificar(C, todos, texto)
        s['itens'] = ver
        s['notas'] = notas_de(regua, ver)
        s['completo'] = True
        s['confiavel'] = confiavel(s)
        s['citacoes_nao_verificadas'] = sum(1 for v in ver.values() if not v['verificado'])
    else:
        s['completo'] = False
    C.jsave(destino, s)
    return s

def fronteira(C):
    return [l for l in C.CAPAZES if C.eh_fronteira(l)]

def ordem_painel(C, ja, rodada, cap=CAP_ROT):
    try:
        import estrategia_saida as ES
        ES._init(C)
        el = [l for l in fronteira(C) if l not in ja and not C.provedor_bloqueado(l.split(':')[0]) and not ES.em_cooldown(C, l)]
    except Exception:
        el = [l for l in fronteira(C) if l not in ja and not C.provedor_bloqueado(l.split(':')[0])]
    por = {}
    for l in el:
        por.setdefault(l.split(':')[0], []).append(l)
    provs = sorted(por)
    if provs:
        d = rodada % len(provs); provs = provs[d:] + provs[:d]
    for p in provs:
        por[p].sort(key=lambda l: hashlib.md5((l + str(rodada)).encode()).hexdigest())
    out = []
    for v in range(cap):
        for p in provs:
            if v < len(por[p]):
                out.append(por[p][v])
    return out

def rodar_provs(C, labs, fn, limite_ts):
    provs = {}
    for l in labs:
        p = l.split(':')[0]
        if p == 'nvidia':
            p += str(sum(x.split(':')[0] == p for ls in provs.values() for x in ls) % 3)
        provs.setdefault(p, []).append(l)
    ths = []
    for p, ls in provs.items():
        def w(ls=ls):
            for l in ls:
                if C.prazo_atingido() or time.time() > limite_ts:
                    return
                try:
                    fn(l)
                except Exception as e:
                    C.log(f'regua: erro em {l}: {e}')
        th = threading.Thread(target=w, daemon=True); th.start(); ths.append(th)
    for th in ths:
        while th.is_alive() and not C.prazo_atingido() and time.time() < limite_ts:
            th.join(timeout=5)

def confiavel(s):
    af = [v for v in s['itens'].values() if v['status'] != 'AUSENTE' or not v['verificado']]  # so o que o avaliador afirmou cumprir
    if not af:
        return False
    ruins = sum(1 for v in af if not v['verificado'])
    rep = {}
    for v in af:
        q = _norm(v.get('citacao') or ''); rep[q] = rep.get(q, 0) + 1
    return ruins / len(af) <= MAX_NAO_VERIF and max(rep.values()) <= MAX_REPETE

def vistos(C, pasta):
    return {s['label'] for s in (C.jload(f) or {} for f in Path(pasta).glob('*.json')) if s.get('completo') and s.get('label')}

def reverificar(C, regua, st):
    for v in st['versoes']:
        texto = None
        for f in (C.ROOT / RDIR / v).glob('*.json'):
            s = C.jload(f) or {}
            if not s.get('completo'):
                continue
            texto = texto or txt_versao(C, st, v)
            todos = {k: tuple(x) for g in s['grupos'].values() for k, x in (g.get('itens') or {}).items()}
            s['itens'] = verificar(C, todos, texto); s['notas'] = notas_de(regua, s['itens'])
            s['citacoes_nao_verificadas'] = sum(1 for x in s['itens'].values() if not x['verificado'])
            s['confiavel'] = confiavel(s); C.jsave(f, s)

def familia(lab):
    """Mesmo modelo em provedores diferentes e um jurado so."""
    n = lab.split(':', 1)[1].lower().split('/')[-1]
    n = re.sub(r'(:free|-free)$', '', n)
    n = re.sub(r':free$|-free$|-uncensored|-\d{4}(?=$|-)|-120b-a12b|-\d+b(?:-it)?$|-0731|-1214', '', n)
    return n.replace('qwen4-35b-a3b', 'qwen4-35b').replace('gemini-helium', 'gemini-4-helium')

def completos(C, pasta, por_familia=True):
    out = {}
    fam = set()
    for f in sorted(Path(pasta).glob('*.json')):
        s = C.jload(f) or {}
        if s.get('completo') and s.get('label') and C.eh_fronteira(s['label']) and confiavel(s):
            if por_familia and familia(s['label']) in fam:
                continue
            fam.add(familia(s['label'])); out[s['label']] = s
    return out

def stats(C, regua, pasta, so=None):
    comp = completos(C, pasta, so is None)
    if so is not None:
        comp = {l: x for l, x in comp.items() if l in so}
    res = {'n': len(comp), 'por_area': {}}
    for a in regua['areas']:
        v = [s['notas'][a] for s in comp.values()]
        res['por_area'][a] = {'media': round(statistics.mean(v), 3) if v else None, 'minima': min(v) if v else None,
                              'falta': round(max(0.0, 9.5 - statistics.mean(v)), 3) if v else None}
    todas = [x for s in comp.values() for x in s['notas'].values()]
    res['media_geral'] = round(statistics.mean(todas), 3) if todas else None
    res['meta_areas'] = bool(comp) and all(res['por_area'][a]['media'] is not None and res['por_area'][a]['media'] >= 9.5 for a in regua['areas'])
    res['meta'] = res['meta_areas'] and len(comp) >= MIN_FRONTEIRA_META
    faltas = {}
    for s in comp.values():
        for k, v in s['itens'].items():
            faltas.setdefault(k, []).append(0.0 if v['status'] == 'ATENDIDA' else 0.5 if v['status'] == 'PARCIAL' else 1.0)
    res['mais_perdidas'] = sorted(([k, round(statistics.mean(v), 3), len(v)] for k, v in faltas.items()), key=lambda x: -x[1])
    return res

def pasta_v(C, v):
    p = C.ROOT / RDIR / v
    p.mkdir(parents=True, exist_ok=True)
    return p

def calibrar(C, regua, h, st, limite_ts):
    cal = st['calibracao']
    if cal.get('situacao') == 'concluida':
        return True
    cal['situacao'] = 'em andamento'
    rodada = cal.get('rodada', 0) + 1
    cal['rodada'] = rodada
    salvar(C, st)
    vs = [v for v in CALIB if v in st['versoes']]
    textos = {v: txt_versao(C, st, v) for v in vs}
    antes = sum(len(completos(C, pasta_v(C, v), False)) for v in vs)
    def todos_ok():
        cs = [completos(C, pasta_v(C, v), False) for v in vs]
        com = set(cs[0]).intersection(*cs[1:])
        esc = {}
        for l in sorted(com):
            esc.setdefault(familia(l), l)
        return sorted(esc.values()), cs
    comuns, cs = todos_ok()
    if len(comuns) < MIN_FRONTEIRA_META:
        ruins = set()
        for v in vs:
            ruins |= vistos(C, pasta_v(C, v)) - set(completos(C, pasta_v(C, v), False))
        fam_ok = {familia(l) for l in comuns}
        el = [l for l in ordem_painel(C, ruins | set(comuns), rodada, cap=99) if familia(l) not in fam_ok]
        nv = {l: sum(l in c for c in cs) for l in el}
        el.sort(key=lambda l: -nv[l])   # primeiro quem ja provou citar direito
        C.log(f'calibracao: {len(comuns)} de {MIN_FRONTEIRA_META} jurados completos nas {len(vs)} versoes; chamando {len(el)} modelos')
        def fn(l):
            for v in vs:
                if len(todos_ok()[0]) >= MIN_FRONTEIRA_META:
                    return
                s = avaliar(C, regua, h, l, v, textos[v], pasta_v(C, v) / (C.safe(l) + '.json'), limite_ts)
                if not s.get('completo') or not confiavel(s):
                    return
        rodar_provs(C, el, fn, limite_ts)
        comuns, cs = todos_ok()
    res = {v: stats(C, regua, pasta_v(C, v), so=set(comuns)) for v in vs}
    cal['jurados'] = comuns
    cal['resultados'] = {v: {'n': r['n'], 'media_geral': r['media_geral'], 'por_area': {a: r['por_area'][a]['media'] for a in r['por_area']}} for v, r in res.items()}
    prontos = len(vs) == len(CALIB) and len(comuns) >= MIN_FRONTEIRA_META
    novos = sum(len(c) for c in cs) - antes
    salvar(C, st)
    escrever_status_regua(C, regua, st)
    if not prontos and not novos and not C.prazo_atingido():
        C.log('calibracao: nenhum voto novo valido; espera de 20 min pelas cotas')
        time.sleep(max(0, min(1200, limite_ts - time.time())))
    if prontos:
        v2 = res.get('v2', {}).get('media_geral'); v82 = res.get('v082_MATRIZ', {}).get('media_geral')
        flags = []
        if v2 is not None and v82 is not None and v2 >= v82:
            flags.append('a v2 (controle mais fraco) nao tirou nota menor que a v082_MATRIZ')
        altas = sum(1 for a, x in res.get('v082_MATRIZ', {}).get('por_area', {}).items() if x.get('media') is not None and x['media'] >= 9.5)
        if altas >= 8:
            flags.append(f'a v082_MATRIZ ja comeca com media >= 9,5 em {altas} de 10 areas')
        if not prontos:
            flags.append('calibracao incompleta: menos de 6 jurados completos nas tres versoes')
        disc = {}
        for k, perda, n in res.get('v082_MATRIZ', {}).get('mais_perdidas', []):
            disc[k] = {'perda_v082': perda}
        for k, perda, n in res.get('v2', {}).get('mais_perdidas', []):
            disc.setdefault(k, {})['perda_v2'] = perda
        for k in disc:
            if 'perda_v082' in disc[k] and 'perda_v2' in disc[k]:
                disc[k]['discriminacao'] = round(disc[k]['perda_v2'] - disc[k]['perda_v082'], 3)
        cal['discriminacao_por_item'] = disc
        conc = {}
        ids = [it['id'] for a in regua['areas'] for it in regua['areas'][a]]
        for v in res:
            comp = {l: x for l, x in completos(C, pasta_v(C, v), False).items() if l in comuns}
            vals = []
            for k in ids:
                stt = [s['itens'][k]['status'] for s in comp.values()]
                if stt:
                    vals.append(max(stt.count(x) for x in set(stt)) / len(stt))
            conc[v] = round(statistics.mean(vals), 3) if vals else None
        cal['concordancia_media'] = conc
        cal['alertas'] = flags
        cal['regua_facil_demais'] = bool(flags)
        cal['situacao'] = 'concluida'
        cal['fim'] = C.now_s()
        C.log(f"calibracao concluida: {json.dumps(cal['resultados'], ensure_ascii=False)}; alertas {flags}")
    salvar(C, st)
    return cal.get('situacao') == 'concluida'

def gerar(C, regua, h, st, cdir):
    vig = st['vigente']
    base = txt_versao(C, st, vig)
    S = stats(C, regua, pasta_v(C, vig))
    gaps = {a: (S['por_area'][a]['falta'] or 0) for a in regua['areas']}
    ordem = sorted(gaps, key=lambda a: -gaps[a])
    hist = st.get('area_tentativas', [])
    area = ordem[0]
    for a in ordem:
        ult = [x for x in hist if x.get('area') == a and x.get('versao') == vig][-2:]
        if len(ult) == 2 and not any(x.get('promovida') for x in ult):
            continue
        area = a; break
    perd = [(k, p) for k, p, n in S['mais_perdidas'] if k.startswith(area + '.')][:5]
    desc = {it['id']: it['exigencia'] for it in regua['areas'][area]}
    lista = '\n'.join(f'- {k} (perda media {p}): {desc[k]}' for k, p in perd) or '\n'.join(f"- {it['id']}: {it['exigencia']}" for it in regua['areas'][area][:5])
    pedido_g = f"""Você é um especialista sênior em macroeconomia de crises, sistemas de alerta antecipado, econometria de previsão e revisão sistemática.
Abaixo estão as exigências da área {area} que o PROMPT DE PESQUISA atual menos cumpre, segundo verificadores independentes, e o prompt atual.
TAREFA: proponha REVISÕES CIRÚRGICAS, em blocos de edição, que façam o prompt cumprir essas exigências com conteúdo real e operacional (instruções concretas, critérios, campos a registrar). Não basta citar palavras-chave da exigência. NÃO reescreva o prompt inteiro: devolva apenas blocos de edição.
Regras:
- Cada trecho a localizar deve ser copiado EXATAMENTE do prompt atual, com pelo menos uma frase inteira.
- Prefira SUBSTITUIR trechos, deixando-os mais precisos. No máximo 6 blocos. O prompt pode crescer no máximo {CRESC_MAX} palavras.
- Não invente estudos, autores, DOIs, URLs ou números que não estejam no prompt atual. Pode citar nomes de fontes públicas de dados.
- Não remova seções obrigatórias, blocos B0 a B11, horizontes H0 a H3 e HX, colunas da tabela nem os idiomas de busca.
- Não copie a lista de exigências para dentro do prompt e não altere a seção final de matriz de conformidade.
- Português.

Formato de cada bloco:
<<<SUBSTITUIR
(trecho exato do prompt atual)
===POR
(novo texto)
>>>FIM

ou:
<<<INSERIR_DEPOIS
(trecho exato após o qual inserir)
===TEXTO
(texto a inserir)
>>>FIM

=== EXIGÊNCIAS MENOS CUMPRIDAS DA ÁREA {area} ===
{lista}

=== PROMPT ATUAL ===
{base}
"""
    import estrategia_saida as ES
    ES._init(C)
    gens = [g for g in ES.ordem_geradores(C, C.estado()) if g in C.BYM and C.eh_fronteira(g)]
    rej = []; tent = 0
    wb = len(base.split())
    for lab in gens:
        if tent >= 4 or C.prazo_atingido():
            break
        if C.provedor_bloqueado(lab.split(':')[0]):
            continue
        tent += 1
        C.log(f'regua: gerando candidata AREA_{area} com {lab}')
        t, err = C.chamar(lab, pedido_g, 12000, tentativas=2, espera_cota=False)
        if not t:
            C.log(f'regua: gerador {lab} falhou: {err}'); continue
        C.tsave(Path(cdir) / f'resposta_{C.safe(lab)}.txt', t)
        cur, apl, falhas, nb = C.aplicar_edicoes(base, t)
        cand = cur if apl else None
        ok, probs = C.validar(cand, base, t, True)
        if not cand and nb:
            probs = [f'{nb} blocos, nenhum trecho localizado']
        if cand and len(cand.split()) - wb > CRESC_MAX:
            probs = list(probs) + [f'cresceu {len(cand.split()) - wb} palavras (limite {CRESC_MAX})']
        if ok and not probs:
            return {'cand': cand, 'gerador': lab, 'area': area, 'rejeitadas': rej}
        rej.append({'gerador': lab, 'problemas': probs})
        C.log(f'regua: candidata de {lab} rejeitada: {probs}')
    return {'cand': None, 'gerador': None, 'area': area, 'rejeitadas': rej, 'tentativas': tent}

def comparar(C, regua, h, st, pend, limite_ts):
    cdir = C.ROOT / pend['dir']
    cand = (cdir / 'candidata.txt').read_text(encoding='utf-8')
    base = txt_versao(C, st, pend['vigente'])
    for lado in ('cand', 'vig'):
        (cdir / lado).mkdir(parents=True, exist_ok=True)
    ja = set(pend.get('painel', []))
    novos = ordem_painel(C, ja, pend.get('fatias', 0) + 1)
    prov = set(completos(C, pasta_v(C, pend['vigente']), False))
    novos.sort(key=lambda l: l not in prov)
    rep_ruins = set()
    for v in st['versoes']:
        rep_ruins |= vistos(C, pasta_v(C, v)) - set(completos(C, pasta_v(C, v), False))
    novos = [l for l in novos if l not in rep_ruins]
    pend['painel'] = list(pend.get('painel', [])) + novos
    def fn(l):
        for lado, tx in (('vig', base), ('cand', cand)):
            avaliar(C, regua, h, l, lado, tx, cdir / lado / (C.safe(l) + '.json'), limite_ts)
    pendentes = [l for l in pend['painel'] if not all((C.jload(cdir / lado / (C.safe(l) + '.json')) or {}).get('completo') for lado in ('cand', 'vig'))]
    pendentes = [l for l in pendentes if not C.provedor_bloqueado(l.split(':')[0])]
    C.log(f"regua: comparacao {pend['nome']}: painel {len(pend['painel'])} ({len(novos)} novos), {len(pendentes)} a avaliar")
    rodar_provs(C, pendentes, fn, limite_ts)

def pares_comp(C, pend):
    cdir = C.ROOT / pend['dir']
    for lado in ('cand', 'vig'):
        (cdir / lado).mkdir(parents=True, exist_ok=True)
    Cc = completos(C, cdir / 'cand', False); Vv = completos(C, cdir / 'vig', False)
    esc = {}
    for l in sorted(set(Cc) & set(Vv)):
        esc.setdefault(familia(l), l)
    pares = sorted(esc.values())
    return pares, Cc, Vv

def decidir(C, regua, pend):
    pares, Cc, Vv = pares_comp(C, pend)
    n = len(pares); area = pend['area']
    info = {'area_alvo': area, 'pares_fronteira': n, 'alvo_pares': PARES_ALVO, 'fatias': pend.get('fatias', 0)}
    g = None; ok = False
    if n >= 2:
        dt = [Cc[k]['notas'][area] - Vv[k]['notas'][area] for k in pares]
        g = statistics.mean(dt); se = statistics.stdev(dt) / math.sqrt(n)
        por = {a: round(statistics.mean(Cc[k]['notas'][a] - Vv[k]['notas'][a] for k in pares), 3) for a in regua['areas']}
        go = statistics.mean(statistics.mean(Cc[k]['notas'][a] - Vv[k]['notas'][a] for a in regua['areas']) for k in pares)
        t95 = T95.get(n - 1, 2.0 if n > 12 else 2.78)
        lim = max(0.10, t95 * se)
        quedas = []
        for a in regua['areas']:
            da = [Cc[k]['notas'][a] - Vv[k]['notas'][a] for k in pares]
            if a != area and statistics.mean(da) < -max(0.10, t95 * statistics.stdev(da) / math.sqrt(n)):
                quedas.append(a)
        info.update({'ganho_area': round(g, 3), 'erro_padrao_area': round(se, 3), 'limiar': round(lim, 3), 'ganho_geral': round(go, 3),
                     'ganho_por_area': por, 'areas_com_queda': quedas})
        ok = g > lim and not quedas and go >= 0
    fat = pend.get('fatias', 0)
    if n >= CORTE_PARES and g is not None and g <= 0:
        info['decisao'] = 'manter'; info['motivo'] = f'corte rapido: ganho {g:.3f} na area {area} com {n} pares'
    elif n >= PARES_ALVO and ok:
        info['decisao'] = 'promover'; info['motivo'] = 'area alvo subiu acima do limiar sem queda relevante nas outras'
    elif n >= PARES_MAX or fat >= MAX_FATIAS:
        info['decisao'] = 'manter'; info['motivo'] = 'limite de pares ou fatias sem atender aos criterios'
    else:
        info['decisao'] = 'coletar'; info['motivo'] = f'{n} de {PARES_ALVO} pares'
    return info

def escrever_status_regua(C, regua, st):
    S = stats(C, regua, pasta_v(C, st['vigente']))
    C.jsave(C.ROOT / 'regua' / 'resumo_regua.json', {'vigente': st['vigente'], 'stats': S, 'calibracao': st.get('calibracao'),
                                                     'pendente': st.get('pendente'), 'historico': st.get('historico', [])[-10:], 'quando': C.now_s()})

def tempo_longo(C, seg=600):
    """Ate 10 minutos por resposta (so em memoria)."""
    import free_pool as FP
    orig = FP._http_json
    if getattr(orig, 'longo', False):
        return
    def novo(url, data, headers, timeout=seg):
        return orig(url, data, headers, timeout=max(seg, timeout or 0))
    novo.longo = True
    FP._http_json = novo
    FP.SOCKET_TIMEOUT = max(seg, getattr(FP, 'SOCKET_TIMEOUT', 0) or 0)

def rodar(C):
    import fcntl
    lock = open(C.CICLO / 'ciclo.lock', 'w')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except Exception:
        print('ciclo ja em execucao'); return
    regua, h = carregar_regua(C)
    st = estado_r(C, h)
    if st.get('hash') != h:
        raise RuntimeError('hash da regua mudou em relacao ao estado; parar para nao misturar reguas')
    if st.get('encerrado'):
        C.log(f"regua: ja encerrado: {st['encerrado']}"); return
    nova = 'v083_PAGA'   # 29/12/2026: escolhida pelo usuario apos a rodada paga
    if nova not in st['versoes'] and (C.ROOT / 'versoes' / f'prompt_{nova}.txt').exists():
        st['versoes'][nova] = f'versoes/prompt_{nova}.txt'
        st['historico'].append({'ciclo': 94, 'inicio': C.now_s(), 'fim': C.now_s(), 'vigente_antes': st['vigente'], 'estrategia': 'RODADA_PAGA', 'promovida': nova,
                                'resultado': 'v083_PAGA adotada por decisao do usuario apos a rodada paga'})
        st['vigente'] = nova; st.pop('pendente', None); salvar(C, st)
        C.log(f'regua: vigente agora e {nova} (decisao do usuario)')
    reverificar(C, regua, st)
    tempo_longo(C)
    C.cotas_dos_registros()
    C.log(f"REGUA OBJETIVA ativa (hash {h[:12]}); vigente {st['vigente']}; fronteira capaz {len(fronteira(C))}")
    threading.Thread(target=C.vigia_commit, args=([C.estado()],), daemon=True).start()  # salva o andamento a cada 5 minutos
    fim_util = C.JOB_FIM - 300
    motivo = None
    erros = 0
    while True:
        if C.PARAR['motivo'] or time.time() >= fim_util:
            motivo = C.PARAR['motivo'] or 'fim do tempo deste job'; break
        try:
            if not calibrar(C, regua, h, st, fim_util):
                continue
            vig = st['vigente']
            S = stats(C, regua, pasta_v(C, vig))
            if S['n'] < MIN_FRONTEIRA_META:
                texto = txt_versao(C, st, vig)
                ja = vistos(C, pasta_v(C, vig))
                labs = ordem_painel(C, ja, int(time.time()) % 7)[:30]
                lim = min(fim_util, time.time() + FATIA_SEG)
                if labs:
                    rodar_provs(C, labs, lambda l: avaliar(C, regua, h, l, vig, texto, pasta_v(C, vig) / (C.safe(l) + '.json'), lim), lim)
                S = stats(C, regua, pasta_v(C, vig))
            if S['meta'] and not st['calibracao'].get('regua_facil_demais'):
                st['encerrado'] = f"meta atingida com a regua objetiva em {C.now_s()}"; salvar(C, st); motivo = 'meta'; break
            pend = st.get('pendente')
            if pend and pend.get('vigente') != vig:
                st.pop('pendente', None); pend = None
            if not pend:
                n = max([x.get('ciclo', 0) for x in st['historico']] or [94]) + 1
                st['ciclo'] = n
                cdir = C.CICLO / 'regua' / f'ciclo_{n:03d}'; cdir.mkdir(parents=True, exist_ok=True)
                g = gerar(C, regua, h, st, cdir)
                if not g.get('cand'):
                    if g.get('rejeitadas'):
                        st['historico'].append({'ciclo': n, 'inicio': C.now_s(), 'vigente_antes': vig, 'estrategia': f"AREA_{g['area']}", 'area_alvo': g['area'],
                                                'candidata': 'rejeitada', 'problemas': [f"{x['gerador']}: " + '; '.join(x['problemas']) for x in g['rejeitadas']],
                                                'resultado': 'candidata rejeitada na validação'})
                        st['area_tentativas'].append({'ciclo': n, 'area': g['area'], 'versao': vig, 'promovida': False, 'rejeitada': True})
                        salvar(C, st); continue
                    motivo = 'nenhum gerador de fronteira disponivel agora'; break
                C.tsave(cdir / 'candidata.txt', g['cand'])
                pend = {'nome': f"c{n:03d}_AREA_{g['area']}", 'ciclo': n, 'dir': str(cdir.relative_to(C.ROOT)), 'vigente': vig, 'area': g['area'],
                        'gerador': g['gerador'], 'fatias': 0, 'painel': [], 'inicio': C.now_s(), 'hash': h}
                st['pendente'] = pend; salvar(C, st)
            pend['fatias'] = pend.get('fatias', 0) + 1
            antes = len(pares_comp(C, pend)[0])
            comparar(C, regua, h, st, pend, min(fim_util, time.time() + FATIA_SEG))
            depois = len(pares_comp(C, pend)[0])
            if depois == antes:
                pend['fatias'] -= 1
            info = decidir(C, regua, pend)
            pend['ultima'] = info; salvar(C, st)
            C.log(f"regua: {pend['nome']}: {json.dumps(info, ensure_ascii=False)}")
            if info['decisao'] == 'coletar':
                if depois == antes and not ordem_painel(C, set(pend['painel']), pend['fatias'] + 2):
                    motivo = 'sem avaliadores de fronteira disponiveis agora'; break
                if C.prazo_atingido():
                    motivo = C.PARAR['motivo'] or 'interrompida'; break
                continue
            cdir = C.ROOT / pend['dir']
            hh = {'ciclo': pend['ciclo'], 'inicio': pend['inicio'], 'fim': C.now_s(), 'vigente_antes': pend['vigente'], 'dir': pend['dir'],
                  'gerador': pend['gerador'], 'estrategia': f"AREA_{pend['area']}", 'area_alvo': pend['area'], 'candidata': pend['nome'],
                  'comparacao': info, 'regua': 'exigencias_v1'}
            if info['decisao'] == 'promover':
                novo = f"v{pend['ciclo']:03d}_AREA_{pend['area']}"
                C.tsave(C.ROOT / 'versoes' / f'prompt_{novo}.txt', (cdir / 'candidata.txt').read_text(encoding='utf-8'))
                st['versoes'][novo] = f'versoes/prompt_{novo}.txt'
                for f in (cdir / 'cand').glob('*.json'):
                    s = C.jload(f) or {}
                    if s.get('completo'):
                        s['versao'] = novo; C.jsave(pasta_v(C, novo) / f.name, s)
                st['vigente'] = novo; hh['promovida'] = novo
                hh['resultado'] = f"candidata venceu na area {pend['area']} (ganho {info.get('ganho_area')}, {info['pares_fronteira']} pares de fronteira) e virou vigente"
            else:
                hh['resultado'] = f"vigente mantida; area {pend['area']}: ganho {info.get('ganho_area')}, {info['pares_fronteira']} pares; {info['motivo']}"
            st['area_tentativas'].append({'ciclo': pend['ciclo'], 'area': pend['area'], 'versao': pend['vigente'], 'promovida': bool(hh.get('promovida'))})
            st['historico'].append(hh)
            st.pop('pendente', None); salvar(C, st)
            C.log(f"regua: ciclo {pend['ciclo']}: {hh['resultado']}")
            erros = 0
        except Exception as e:
            erros += 1
            C.log(f'ERRO na regua objetiva: {e}\n{traceback.format_exc()}')
            salvar(C, st)
            if erros >= 3:
                motivo = 'erros repetidos na regua objetiva'; break
            time.sleep(20)
    st['ultima_saida'] = {'motivo': motivo, 'quando': C.now_s()}
    salvar(C, st)
    try:
        escrever_status_regua(C, regua, st)
    except Exception as e:
        C.log(f'regua: status: {e}')
    C.PARAR['fim_processo'] = True
    C.log(f'regua: fim do job: {motivo}')
