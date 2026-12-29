#!/usr/bin/env python3
"""Estrategia de saida do plato (aprovada pelo usuario em 27/12/2026). Somente IAs gratuitas do free_pool.

1. Votos pendentes persistentes: a candidata fica em st['candidata_pendente'] e junta pares validos ao longo de
   varias fatias, ciclos e jobs, ate ter PARES_ALVO (30) pares ou MAX_FATIAS fatias. Enquanto junta, nao se gera
   candidata nova. Decisao: promove se ganho > max(RUIDO, 2 erros-padrao do ganho pareado).
2. Painel maior e rotativo: avaliadores sorteados entre todos os capazes de ler o prompt inteiro (menos os cortados),
   em rodizio por roteador, com teto por roteador por fatia; modelos de fronteira disponiveis entram primeiro;
   roteadores/modelos com erro de cota ou 429 recente ficam em espera (cooldown).
3. Matriz de conformidade: secao final acrescentada a vigente, gerada por modelo de fronteira gratuito e validada em codigo.
4. "Para dar 10 falta": cada avaliacao pede, na mesma chamada, uma linha do que falta para 10 na pior area;
   agregacao em resultado/para_10_falta.md e envio dos itens mais repetidos ao gerador cirurgico.
"""
import os, re, json, time, math, statistics, hashlib, glob, traceback, threading
from pathlib import Path

PARES_ALVO = int(os.environ.get('CICLO_PARES_ALVO') or 30)
PARES_MIN_DECISAO = 12
MAX_FATIAS = int(os.environ.get('CICLO_MAX_FATIAS_PENDENTE') or 5)
CAP_ROTEADOR = int(os.environ.get('CICLO_CAP_ROTEADOR') or 6)
MAX_NOVOS_POR_FATIA = int(os.environ.get('CICLO_MAX_NOVOS_FATIA') or 60)
COOLDOWN_429 = 45 * 60
ATIVA = os.environ.get('CICLO_ESTRATEGIA_SAIDA', '1') != '0'
MARCA_MATRIZ = 'Matriz de conformidade'

PEND_P = COOL_P = FALTA_MD = FALTA_JSON = None

def _init(C):
    global PEND_P, COOL_P, FALTA_MD, FALTA_JSON
    PEND_P = C.CICLO / 'candidata_pendente.json'
    COOL_P = C.CICLO / 'cooldown_painel.json'
    FALTA_MD = C.RES / 'para_10_falta.md'
    FALTA_JSON = C.RES / 'para_10_falta.json'

# ------------------------------------------------------------------ cooldown
def _cool_load(C):
    return C.jload(COOL_P, {}) or {}

def em_cooldown(C, lab):
    d = _cool_load(C)
    agora = time.time()
    for k in (lab, 'prov:' + lab.split(':')[0]):
        v = d.get(k)
        if v and v.get('ate', 0) > agora:
            return True
    return False

def registrar_falhas(C, cdir, pan):
    """Le as tentativas gravadas na comparacao e poe em espera quem deu cota, 429, 404 ou contexto."""
    d = _cool_load(C)
    agora = time.time()
    for lab in pan:
        for lado in ('cand', 'vig'):
            s = C.jload(Path(cdir) / 'aval' / lado / (C.safe(lab) + '.json')) or {}
            for t in (s.get('tentativas') or [])[-2:]:
                if t.get('status') != 'erro':
                    continue
                err = str(t.get('erro', ''))
                cl = t.get('classe') or ''
                if err.startswith('cota diaria esgotada') or cl == 'cota diaria esgotada':
                    prov = lab.split(':')[0]
                    try:
                        ate = C.proximo_reset(prov, agora)
                    except Exception:
                        ate = agora + 6 * 3600
                    d['prov:' + prov] = {'ate': ate, 'motivo': 'cota diaria', 'quando': C.now_s()}
                elif cl == 'limite de taxa (429)' or '429' in err:
                    d[lab] = {'ate': agora + COOLDOWN_429, 'motivo': '429', 'quando': C.now_s()}
                elif err.startswith(('descontinuado', 'contexto')) or cl in ('descontinuado ou 404', 'contexto pequeno'):
                    d[lab] = {'ate': agora + 7 * 86400, 'motivo': cl or err[:40], 'quando': C.now_s()}
    d = {k: v for k, v in d.items() if v.get('ate', 0) > agora}
    C.jsave(COOL_P, d)

# ------------------------------------------------------------------ painel rotativo
def elegiveis(C, st):
    try:
        cortados = set(C.cortes_painel(st))
    except Exception:
        cortados = set()
    el = [l for l in C.CAPAZES if l not in cortados]
    if getattr(C, 'SO_FRONTEIRA', False):
        el = [l for l in el if C.eh_fronteira(l)]
    return el

def painel_rotativo(C, st, ja, fatia):
    """Novos avaliadores para esta fatia: rodizio por roteador, teto por roteador, fronteira primeiro."""
    el = [l for l in elegiveis(C, st) if l not in ja]
    por = {}
    for l in el:
        p = l.split(':')[0]
        if C.provedor_bloqueado(p) or em_cooldown(C, l):
            continue
        por.setdefault(p, []).append(l)
    provs = sorted(por)
    if not provs:
        return []
    desl = fatia % len(provs)
    provs = provs[desl:] + provs[:desl]
    filas = {}
    for p in provs:
        ls = sorted(por[p], key=lambda l: hashlib.md5(l.encode()).hexdigest())
        k = fatia % len(ls)
        ls = ls[k:] + ls[:k]
        fr = [l for l in ls if C.eh_fronteira(l)]
        nf = [l for l in ls if not C.eh_fronteira(l)]
        filas[p] = (fr + nf)[:CAP_ROTEADOR]
    novos = []
    # rodizio: a cada volta, um modelo de cada roteador; fronteira ja esta na frente de cada fila
    for volta in range(CAP_ROTEADOR):
        for p in provs:
            if volta < len(filas[p]) and len(novos) < MAX_NOVOS_POR_FATIA:
                novos.append(filas[p][volta])
        if len(novos) >= MAX_NOVOS_POR_FATIA:
            break
    return novos

def ampliar_painel(C, st, cdir, fatia):
    cdir = Path(cdir)
    pan = C.jload(cdir / 'painel.json', []) or []
    novos = painel_rotativo(C, st, set(pan), fatia)
    if novos:
        pan = pan + novos
        C.jsave(cdir / 'painel.json', pan)
        ordem = C.jload(cdir / 'ordem.json', {}) or {}
        for i, lab in enumerate(pan):
            ordem.setdefault(lab, 'cand_primeiro' if i % 2 else 'vig_primeiro')
        C.jsave(cdir / 'ordem.json', ordem)
    return pan, novos

# ------------------------------------------------------------------ estatistica da decisao
def estatistica_pares(C, cdir):
    """Diferencas pareadas (candidata - vigente), com a mesma regra de corte de resultado_comparacao."""
    cdir = Path(cdir)
    pan = C.jload(cdir / 'painel.json', []) or []
    Cv, Vv = {}, {}
    for lab in pan:
        for nome, D in (('cand', Cv), ('vig', Vv)):
            s = C.jload(cdir / 'aval' / nome / (C.safe(lab) + '.json'))
            if s:
                C.extrai_valida(s)
                if s.get('valido'):
                    D[lab] = s['notas']
    if C.CORTE_ATIVO:
        try:
            base_corte = set(C.cortes_painel(C.estado()))
        except Exception:
            base_corte = set()
        for lab in pan:
            if C.eh_fronteira(lab):
                continue
            if lab in base_corte or (lab in Vv and min(Vv[lab][a]['nota'] for a in C.A) <= C.CORTE_NOTA):
                Cv.pop(lab, None); Vv.pop(lab, None)
    pares = sorted(set(Cv) & set(Vv))
    return pares, [C.pm(Cv[k]) - C.pm(Vv[k]) for k in pares]

PISO_ESTATISTICO = 0.08   # piso minimo quando ha 30+ pares (substitui o piso fixo de 0,17)
MIN_PARES_CORTE = 12
MIN_PARES_FUTIL = 20

def avaliar_decisao(C, cdir, fatias):
    """Decisao com votos acumulados, corte rapido e limiar estatistico (ajustes de 28/12/2026).
    - 12+ pares e ganho <= 0: descarta na hora.
    - 20+ pares e ganho + 2 erros-padrao < limiar de promocao: sem chance realista, descarta.
    - 30+ pares: promove se ganho > max(0,08; 2 erros-padrao).
    - limite de fatias com menos de 30 pares: mantem a regra antiga (ganho > max(0,17; 2 erros-padrao))."""
    pares, d = estatistica_pares(C, cdir)
    n = len(pares)
    info = {'pares_acumulados': n, 'alvo_pares': PARES_ALVO, 'fatias': fatias, 'max_fatias': MAX_FATIAS}
    g = None; se = None
    if n >= 2:
        sd = statistics.stdev(d)
        se = sd / math.sqrt(n)
        g = statistics.mean(d)
        info.update({'ganho': round(g, 3), 'desvio_diferencas': round(sd, 3), 'erro_padrao': round(se, 3)})
    elif n == 1:
        g = d[0]; info['ganho'] = round(g, 3)
    limiar30 = max(PISO_ESTATISTICO, 2 * se) if se is not None else PISO_ESTATISTICO
    limiar_poucos = max(C.RUIDO, 2 * se) if se is not None else C.RUIDO
    info['limiar'] = round(limiar30 if n >= PARES_ALVO else limiar_poucos, 3)
    if n >= PARES_ALVO:
        info['decisao'] = 'promover' if (g is not None and g > limiar30) else 'manter'
        info['motivo'] = 'alvo de pares atingido'
    elif n >= MIN_PARES_CORTE and g is not None and g <= 0:
        info['decisao'] = 'manter'
        info['motivo'] = f'corte rapido: ganho {g:.3f} com {n} pares (empatada ou perdendo)'
    elif n >= MIN_PARES_FUTIL and g is not None and se is not None and g + 2 * se < limiar30:
        info['decisao'] = 'manter'
        info['motivo'] = f'corte rapido: mesmo o limite superior {g + 2 * se:.3f} fica abaixo do limiar {limiar30:.3f} ({n} pares)'
    elif fatias >= MAX_FATIAS and n >= PARES_MIN_DECISAO:
        info['decisao'] = 'promover' if (g is not None and n >= 2 and g > limiar_poucos) else 'manter'
        info['motivo'] = 'limite de fatias atingido'
    elif fatias >= MAX_FATIAS:
        info['decisao'] = 'manter'
        info['motivo'] = f'limite de fatias com apenas {n} pares validos; inconclusiva'
    else:
        info['decisao'] = 'coletar'
        info['motivo'] = f'{n} de {PARES_ALVO} pares'
    return info

# ------------------------------------------------------------------ "para dar 10 falta"
EXTRA_PARA10 = ("DEPOIS do objeto JSON, escreva mais uma linha, exatamente neste formato:\n"
                "PARA_10_FALTA | Ax | uma linha concreta dizendo o que falta no texto para a area Ax (a area em que voce deu a sua menor nota) chegar a 10\n")

EXTRA_PARA95 = ("DEPOIS do objeto JSON, para CADA area em que voce deu nota abaixo de 9,5, escreva uma linha, exatamente neste formato:\n"
                "PARA_9_5 | Ax | a mudanca concreta que falta no texto para a area Ax chegar a 9,5\n"
                "Se todas as areas tiverem 9,5 ou mais, escreva: PARA_9_5 | nenhuma\n")

def rubrica(C):
    R = C.AR.RUBRICA
    if getattr(C, 'SO_FRONTEIRA', False):
        marca = '=== TEXTO A AVALIAR ==='
        if marca in R:
            return R.replace(marca, EXTRA_PARA95 + chr(10) + marca, 1)
        return R + chr(10) + EXTRA_PARA95
    marca = '=== TEXTO A AVALIAR ==='
    if marca in R:
        return R.replace(marca, EXTRA_PARA10 + '\n' + marca, 1)
    return R + '\n' + EXTRA_PARA10

def instalar_rubrica(C):
    if getattr(C, '_rubrica_para10', False):
        return
    orig = C.avaliar_um
    def avaliar_um(lab, texto, destino, limite_ts=None, cancel=None):
        s0 = C.jload(Path(destino))
        if s0 and s0.get('concluido'):
            return orig(lab, texto, destino, limite_ts=limite_ts, cancel=cancel)
        guarda = C.AR.RUBRICA
        try:
            C.AR.RUBRICA = rubrica(C)
            return orig(lab, texto, destino, limite_ts=limite_ts, cancel=cancel)
        finally:
            C.AR.RUBRICA = guarda
    C.avaliar_um = avaliar_um
    orig_fundo = C.avaliar_fundo_um
    def avaliar_fundo_um(lab, texto, destino):
        guarda = C.AR.RUBRICA
        try:
            C.AR.RUBRICA = rubrica(C)
            return orig_fundo(lab, texto, destino)
        finally:
            C.AR.RUBRICA = guarda
    C.avaliar_fundo_um = avaliar_fundo_um
    C._rubrica_para10 = True

RE_FALTA = re.compile(r'PARA[_ ]?10[_ ]?FALTA\s*\**\s*\|?\s*\**\s*(A(?:10|[1-9]))\b\s*\**\s*[:|\-]?\s*(.+)', re.I)

def extrair_falta(s):
    for t in reversed([x.get('texto') for x in s.get('tentativas', []) if x.get('texto')]):
        m = RE_FALTA.search(t)
        if m:
            txt = m.group(2).strip().strip('"').strip()
            if len(txt) >= 8:
                return m.group(1).upper(), txt[:400]
    return None

STOP = set('para com que uma dos das por mais como sem sua seu seus suas isso este esta esse essa pelo pela nos nas aos deve devem ser sao está estão tambem também quando onde cada entre sobre muito pouco ainda pode podem todo toda todos todas texto prompt estudo estudos'.split())

def _tokens(t):
    return {w for w in re.findall(r'[a-záàâãéêíóôõúç]{4,}', t.lower()) if w not in STOP}

def coletar_faltas(C, st):
    vig = st['vigente']
    try:
        cortados = set(C.cortes_painel(st))
    except Exception:
        cortados = set()
    arquivos = []
    rd = st['avaliacoes_completas'].get(vig)
    if rd:
        arquivos += glob.glob(str(C.AVAL / rd / 'modelos' / '*.json'))
    for h in st['historico']:
        if h.get('vigente_antes') == vig and h.get('dir'):
            arquivos += glob.glob(str(C.ROOT / h['dir'] / 'aval' / 'vig' / '*.json'))
    p = st.get('candidata_pendente')
    if p and p.get('vigente') == vig:
        arquivos += glob.glob(str(C.ROOT / p['dir'] / 'aval' / 'vig' / '*.json'))
    itens = {}
    for f in arquivos:
        s = C.jload(f, {}) or {}
        lab = s.get('label')
        if not lab or lab in cortados or C.incapaz(lab):
            continue
        try:
            C.extrai_valida(s)
        except Exception:
            continue
        if not s.get('valido'):
            continue
        x = extrair_falta(s)
        if x:
            itens[lab] = {'area': x[0], 'falta': x[1], 'fonte': 'para_10_falta'}
    notas = C.notas_da_versao(st, vig)
    gener = ('', '...', 'nenhum relevante', 'nenhum', 'n/a', 'none')
    for lab, v in notas.items():
        if lab in itens:
            continue
        a = min(C.A, key=lambda a: v[a]['nota'])
        dd = (v[a].get('defeito') or '').strip()
        if dd.lower() in gener:
            continue
        itens[lab] = {'area': a, 'falta': dd[:400], 'fonte': 'defeito da pior area'}
    return itens

def agrupar(itens):
    grupos = []
    for lab, it in sorted(itens.items()):
        tk = _tokens(it['falta'])
        melhor = None; melhor_j = 0
        for g in grupos:
            if g['area'] != it['area']:
                continue
            u = tk | g['tokens']
            j = len(tk & g['tokens']) / len(u) if u else 0
            if j > melhor_j:
                melhor_j = j; melhor = g
        if melhor and melhor_j >= 0.22:
            melhor['membros'].append((lab, it)); melhor['tokens'] |= tk
        else:
            grupos.append({'area': it['area'], 'tokens': set(tk), 'membros': [(lab, it)]})
    grupos.sort(key=lambda g: (-len(g['membros']), g['area']))
    out = []
    for g in grupos:
        rep = max((it['falta'] for _, it in g['membros']), key=len)
        out.append({'area': g['area'], 'n': len(g['membros']), 'exemplo': rep,
                    'avaliadores': [l for l, _ in g['membros']],
                    'diretas': sum(1 for _, it in g['membros'] if it['fonte'] == 'para_10_falta')})
    return out

def agregar_para10(C, st, consolidar=True):
    itens = coletar_faltas(C, st)
    grupos = agrupar(itens)
    diretas = sum(1 for it in itens.values() if it['fonte'] == 'para_10_falta')
    cons = ''
    anterior = C.jload(FALTA_JSON, {}) or {}
    if anterior.get('versao') == st['vigente'] and anterior.get('diretas') == diretas:
        cons = anterior.get('consolidado') or ''
    elif consolidar and grupos and diretas >= 3 and not C.prazo_atingido():
        lista = '\n'.join(f"{g['area']} ({g['n']} avaliadores): {g['exemplo']}" for g in grupos[:30])
        pedido = ("Varios avaliadores independentes disseram o que falta a um prompt de pesquisa para chegar a 10 em sua pior area. "
                  "Abaixo estao os grupos ja formados por semelhanca, com a area e o numero de avaliadores.\n"
                  "TAREFA: consolide em ate 10 itens, do mais repetido para o menos repetido, juntando grupos que pedem a mesma coisa. "
                  "Cada item: area, quantos avaliadores pedem, e a correcao concreta e cirurgica sugerida. Nao invente numeros, estudos ou fontes. Portugues.\n\n" + lista)
        for lab in C.DIAGNOSTICOS:
            if lab not in C.BYM or C.provedor_bloqueado(lab.split(':')[0]):
                continue
            t, err = C.chamar(lab, pedido, 3000, tentativas=1, espera_cota=False)
            if t and len(t.strip()) > 80:
                cons = re.sub(r'<think>.*?</think>', '', t, flags=re.S).strip(); break
    L = ['# Para dar 10, falta', '', f"Atualizado em {C.now_s()} (horario de Brasilia). Versao vigente: {st['vigente']}.",
         f"Avaliadores com linha \"para dar 10 falta\": {diretas}. Complemento pelo defeito registrado na pior area: {len(itens) - diretas}.", '',
         '## Itens mais repetidos (agrupados por semelhanca)', '']
    for g in grupos[:15]:
        L.append(f"- {g['area']} | {g['n']} avaliadores ({g['diretas']} respostas diretas) | {g['exemplo']}")
    if not grupos:
        L.append('- Ainda nao ha itens.')
    if cons:
        L += ['', '## Consolidacao por modelo de fronteira gratuito', '', cons]
    C.tsave(FALTA_MD, '\n'.join(L) + '\n')
    C.jsave(FALTA_JSON, {'versao': st['vigente'], 'quando': C.now_s(), 'diretas': diretas, 'total': len(itens),
                         'grupos': grupos[:30], 'consolidado': cons})
    return grupos

def texto_para10(C, st, k=8):
    d = C.jload(C.RES / 'para_10_falta.json', {}) or {}
    if d.get('versao') != st['vigente']:
        return ''
    gs = d.get('grupos', [])[:k]
    if not gs:
        return ''
    txt = '\n'.join(f"- {g['area']} ({g['n']} avaliadores): {g['exemplo']}" for g in gs)
    if d.get('consolidado'):
        txt += '\n\nConsolidacao:\n' + d['consolidado'][:3000]
    return txt

# ------------------------------------------------------------------ matriz de conformidade
def extrair_matriz(t):
    if not t:
        return None
    t = re.sub(r'<think>.*?</think>', '', t, flags=re.S)
    m = list(re.finditer(r'<<<\s*MATRIZ\s*\n(.*?)(?:>>>\s*FIM[_ ]?MATRIZ|\Z)', t, re.S | re.I))
    if m:
        corpo = m[-1].group(1)
    else:
        i = t.lower().find(MARCA_MATRIZ.lower())
        if i < 0:
            return None
        corpo = t[i:]
    corpo = corpo.replace(chr(96) * 3, '').strip()
    if not corpo.lower().startswith(MARCA_MATRIZ.lower()):
        corpo = MARCA_MATRIZ + '\n' + corpo
    return corpo.strip() + '\n'

def validar_matriz(C, matriz, base):
    probs = []
    if not matriz:
        return False, ['sem matriz']
    for a in C.A:
        if not re.search(r'\b' + a + r'\b', matriz):
            probs.append(f'nao cobre {a}')
    w = len(matriz.split())
    if w < 80:
        probs.append(f'matriz curta ({w} palavras)')
    if w > 650:
        probs.append(f'matriz longa ({w} palavras)')
    if MARCA_MATRIZ.lower() in base.lower():
        probs.append('a vigente ja tem matriz')
    return (not probs), probs

def gerar_matriz(C, st, cdir):
    base = C.vigente_txt(st)
    areas = '\n'.join(f'{a} {C.NOMES[a]}' for a in C.A)
    pedido = ("Voce e um especialista em revisao sistematica e sistemas de alerta antecipado.\n"
              "Abaixo esta um PROMPT DE PESQUISA. Escreva uma secao final curta, chamada 'Matriz de conformidade', que sera acrescentada ao fim do prompt.\n"
              "Para cada uma das 10 areas abaixo, escreva uma linha dizendo em quais secoes (use os titulos e numeros das secoes do proprio prompt) e de que forma o prompt atende aquela area.\n"
              "Areas:\n" + areas + "\n\nRegras:\n"
              "- Nao invente numeros, estudos, autores, DOIs ou URLs; use apenas numeros que ja aparecem no prompt.\n"
              "- Nao escreva mensagens dirigidas a avaliadores, pedidos de nota, nem juizos sobre a qualidade do texto.\n"
              "- Nao reescreva nem repita o prompt; devolva somente a secao nova.\n"
              "- Entre 150 e 500 palavras, em portugues.\n"
              "Formato:\n<<<MATRIZ\nMatriz de conformidade\nA1 ...: ...\n...\nA10 ...: ...\n>>>FIM_MATRIZ\n\n=== PROMPT ===\n" + base)
    rejeitadas = []
    ordem = [g for g in C.DIAGNOSTICOS if g in C.BYM]
    k0 = st.get('matriz_idx', 0)
    tent = 0
    for k in range(len(ordem)):
        if tent >= 4 or C.prazo_atingido():
            break
        lab = ordem[(k0 + k) % len(ordem)]
        if C.provedor_bloqueado(lab.split(':')[0]):
            continue
        tent += 1
        st['matriz_idx'] = (k0 + k + 1) % len(ordem)
        t, err = C.chamar(lab, pedido, 4000, tentativas=1, espera_cota=False)
        if not t:
            C.log(f'matriz: {lab} falhou: {err}'); continue
        C.tsave(Path(cdir) / f'matriz_resposta_{C.safe(lab)}.txt', t)
        matriz = extrair_matriz(t)
        okm, pm_ = validar_matriz(C, matriz, base)
        cand = base.rstrip() + '\n\n' + matriz if matriz else None
        probs = []
        if cand:
            _, probs = C.validar(cand, base, t, True)
            # a secao acrescentada muda o fechamento; o corpo original fica intacto, entao esse aviso nao vale aqui
            probs = [p for p in probs if not p.startswith('truncada')]
            if not cand.startswith(base.rstrip()):
                probs.append('corpo original alterado')
        else:
            probs = ['sem matriz']
        probs += pm_
        if not probs:
            C.tsave(Path(cdir) / 'matriz.txt', matriz)
            return {'gerador': lab, 'estrategia': 'MATRIZ', 'estrategia_desc': 'Matriz de conformidade acrescentada ao fim da vigente',
                    'cand': cand, 'rejeitadas': rejeitadas, 'modo': 'matriz de conformidade'}
        rejeitadas.append({'gerador': lab, 'estrategia': 'MATRIZ', 'problemas': probs})
        C.log(f'matriz de {lab} rejeitada: {probs}')
    return {'gerador': None, 'estrategia': 'MATRIZ', 'cand': None, 'rejeitadas': rejeitadas, 'erro': 'matriz nao gerada', 'tentativas': tent}

# ------------------------------------------------------------------ geradores de fronteira aprovados (28/12/2026)
PREFERIDOS = ['cohere:command-a-03-2025']

def estat_geradores(C, st):
    """Por gerador: candidatas que passaram na validacao e candidatas rejeitadas, desde o ciclo 22."""
    ok, rej = {}, {}
    for h in st.get('historico', []):
        if (h.get('ciclo') or 0) < 22:
            continue
        g = h.get('gerador')
        if g and h.get('candidata') and h.get('candidata') != 'rejeitada':
            ok[g] = ok.get(g, 0) + 1
        for x in h.get('rejeitadas_antes') or []:
            if x.get('gerador'):
                rej[x['gerador']] = rej.get(x['gerador'], 0) + 1
        if h.get('candidata') == 'rejeitada':
            probs = h.get('problemas') or []
            nomes = set()
            for pb in probs:
                for gg in C.GERADORES:
                    if pb.startswith(gg + ':'):
                        nomes.add(gg)
            for gg in nomes:
                rej[gg] = rej.get(gg, 0) + 1
    return ok, rej

def ordem_geradores(C, st):
    """Fronteira primeiro, ordenada por taxa de rejeicao (menor antes) e aprovacoes; preferidos no topo.
    Nao fronteira e fronteira com rejeicao alta (>= 3 rejeicoes e taxa >= 0,75) vao para o fim, como reserva."""
    ok, rej = estat_geradores(C, st)
    base = list(C.GERADORES)
    rot = st.get('ger_idx', 0) % max(1, len(base))
    base = base[rot:] + base[:rot]
    def taxa(g):
        a, b = ok.get(g, 0), rej.get(g, 0)
        return b / (a + b) if a + b else 0.5
    bons, reserva = [], []
    for g in base:
        fr = False
        try:
            fr = C.eh_fronteira(g)
        except Exception:
            pass
        ruim = rej.get(g, 0) >= 3 and taxa(g) >= 0.75
        (bons if fr and not ruim else reserva).append(g)
    bons.sort(key=lambda g: (g not in PREFERIDOS, taxa(g), -ok.get(g, 0)))
    reserva.sort(key=lambda g: (taxa(g), -ok.get(g, 0)))
    if getattr(C, 'SO_FRONTEIRA', False):
        # 28/12/2026: sem reserva de modelos pequenos; so fronteira
        return bons
    return bons + reserva

# ------------------------------------------------------------------ PACOTE_10 (28/12/2026)
LIXO_FALTA = re.compile(r'uma linha concreta dizendo|PARA_10_FALTA|nenhum relevante|j[áa] atinge|plenamente detalhad|output exactly|I need to', re.I)

def itens_pacote(C, st, por_area=3):
    d = C.jload(C.RES / 'para_10_falta.json', {}) or {}
    if d.get('versao') != st['vigente']:
        try:
            agregar_para10(C, st, consolidar=False)
            d = C.jload(C.RES / 'para_10_falta.json', {}) or {}
        except Exception as e:
            C.log(f'pacote: agregacao falhou: {e}')
    notas = C.notas_da_versao(st, st['vigente'])
    if not notas:
        return [], []
    medias = {a: statistics.mean(v[a]['nota'] for v in notas.values()) for a in C.A}
    fracas = sorted(C.A, key=lambda a: medias[a])[:2]
    grupos = [g for g in d.get('grupos', []) if not LIXO_FALTA.search(g.get('exemplo', ''))]
    sel = []
    for a in fracas:
        sel += [g for g in grupos if g['area'] == a][:por_area]
    # area fraca sem item aproveitavel: completa com as proximas areas mais fracas
    for a in sorted(C.A, key=lambda a: medias[a])[2:]:
        if len(sel) >= 4:
            break
        if any(g['area'] == a for g in sel) and all(any(g['area'] == f for g in sel) for f in fracas):
            continue
        sel += [g for g in grupos if g['area'] == a][:2]
    return fracas, sel[:5] if len(sel) > 5 else sel

def quer_pacote(C, st, n):
    """Logo depois de uma nova vitoria, ou em ciclos alternados."""
    if st.get('pacote_para') != st['vigente']:
        return True
    return n % 2 == 0 and st.get('pacote_ultimo_ciclo') != n

def gerar_pacote(C, st, cdir, n):
    base = C.vigente_txt(st)
    fracas, sel = itens_pacote(C, st)
    if not sel:
        return {'gerador': None, 'estrategia': 'PACOTE_10', 'cand': None, 'erro': 'sem itens para o pacote'}
    lista = '\n'.join(f"- {g['area']} ({g['n']} avaliadores): {g['exemplo'][:350]}" for g in sel)
    defeitos, _ = C.juntar_defeitos(st)
    pedido = f"""Você é um especialista sênior em macroeconomia de crises, sistemas de alerta antecipado, econometria de previsão e revisão sistemática.
Abaixo estão os itens mais repetidos pelos avaliadores sobre o que falta para o prompt chegar a 10, concentrados nas duas áreas mais fracas agora ({', '.join(fracas)}), e o PROMPT DE PESQUISA atual.
TAREFA (PACOTE_10): proponha UM pacote coeso de REVISÕES CIRÚRGICAS, em blocos de edição, que atenda de uma vez esses itens, com prioridade para as áreas {', '.join(fracas)}. NÃO reescreva o prompt inteiro e NÃO devolva o texto completo: devolva apenas blocos de edição. Preserve todo o restante do texto.
Regras:
- Cada trecho a localizar deve ser copiado EXATAMENTE do prompt atual, com pelo menos uma frase inteira.
- No máximo 8 blocos; cada bloco deve resolver pelo menos um item da lista.
- Não invente estudos, autores, DOIs, URLs ou números (dados, percentuais, anos, limiares) que não estejam no prompt atual. Pode citar nomes de fontes públicas de dados.
- Não inclua mensagens dirigidas a avaliadores, pedidos de nota, nem afirmações sobre a qualidade do texto.
- Não remova seções obrigatórias, blocos B0 a B11, horizontes H0 a H3 e HX, colunas da tabela nem os idiomas de busca. Não altere a seção final de matriz de conformidade se ela existir.
- Português.

Formato de cada bloco:
<<<SUBSTITUIR
(trecho exato do prompt atual)
===POR
(novo texto que substitui o trecho)
>>>FIM

ou:
<<<INSERIR_DEPOIS
(trecho exato do prompt atual após o qual inserir)
===TEXTO
(texto a inserir)
>>>FIM

=== ITENS MAIS REPETIDOS: PARA DAR 10, FALTA ===
{lista}

=== DEFEITOS APONTADOS ===
{defeitos[:6000]}

=== PROMPT ATUAL ===
{base}
"""
    C.tsave(Path(cdir) / 'pacote_10_itens.txt', lista)
    rejeitadas = []
    tent = 0
    for lab in ordem_geradores(C, st):
        if tent >= 4 or C.prazo_atingido():
            break
        if lab not in C.BYM or C.provedor_bloqueado(lab.split(':')[0]):
            continue
        tent += 1
        C.log(f'gerando candidata PACOTE_10 com {lab} (areas {fracas})')
        t, err = C.chamar(lab, pedido, 12000, tentativas=2, espera_cota=False)
        if not t:
            C.log(f'pacote: {lab} falhou: {err}'); continue
        C.tsave(Path(cdir) / f'resposta_pacote_{C.safe(lab)}.txt', t)
        cur, aplicados, falhas, nblocos = C.aplicar_edicoes(base, t)
        cand = cur if aplicados else None
        ok, probs = C.validar(cand, base, t, True)
        if not cand and nblocos:
            probs = [f'{nblocos} blocos de edicao, nenhum trecho localizado no prompt atual']
        if ok:
            return {'gerador': lab, 'estrategia': 'PACOTE_10', 'estrategia_desc': 'Pacote dos itens mais repetidos do para dar 10 falta nas duas areas mais fracas', 'cand': cand, 'rejeitadas': rejeitadas}
        rejeitadas.append({'gerador': lab, 'estrategia': 'PACOTE_10', 'problemas': probs})
        C.log(f'pacote de {lab} rejeitado: {probs}')
        if cand:
            C.tsave(Path(cdir) / f'rejeitada_pacote_{C.safe(lab)}.txt', cand)
    return {'gerador': None, 'estrategia': 'PACOTE_10', 'cand': None, 'rejeitadas': rejeitadas, 'erro': 'pacote nao gerado', 'tentativas': tent}

# ------------------------------------------------------------------ ciclo com votos persistentes
def _fechar_ciclo(C, st, ec, h):
    n = ec['ciclo']
    marca = f"ciclo {n}: {ec['g']['estrategia']} por {ec['g'].get('gerador')}"
    if marca not in st['estrategias_anteriores']:
        st['estrategias_anteriores'].append(marca)
    h['fim'] = C.now_s()
    st['historico'].append(h)
    st['est_idx'] = (st.get('est_idx', 0) + 1) % len(C.ESTRATEGIAS)
    st.pop('em_curso', None)
    st.pop('candidata_pendente', None)
    C.registrar_minutos(st); C.jsave(C.EST_P, st)

def _decidir(C, st, ec, pend, r, info):
    cdir = C.ROOT / ec['dir']
    n = ec['ciclo']
    cand = (cdir / 'candidata.txt').read_text(encoding='utf-8')
    h = {'ciclo': n, 'inicio': ec['inicio'], 'vigente_antes': ec['vigente_antes'], 'dir': ec['dir'],
         'gerador': ec['g'].get('gerador'), 'estrategia': ec['g']['estrategia'], 'candidata': pend['nome'],
         'comparacao': r, 'decisao_acumulada': info, 'fatias_coleta': pend.get('fatias', 0)}
    if ec['g'].get('rejeitadas'):
        h['rejeitadas_antes'] = ec['g']['rejeitadas']
    if info['decisao'] == 'promover' and st['vigente'] == pend['vigente']:
        novo = f"v{n:03d}_{ec['g']['estrategia']}"
        C.tsave(C.ROOT / 'versoes' / f'prompt_{novo}.txt', cand)
        st['versoes'][novo] = f'versoes/prompt_{novo}.txt'
        st['vigente'] = novo; h['promovida'] = novo
        h['resultado'] = f"candidata venceu com votos acumulados ({info['pares_acumulados']} pares, ganho {info.get('ganho')}, limiar {info.get('limiar')}) e virou vigente"
        C.rodada_completa(st, novo)
    else:
        h['resultado'] = f"vigente mantida apos votos acumulados ({info['pares_acumulados']} pares, ganho {info.get('ganho')}, limiar {info.get('limiar')}; {info['motivo']})"
    if info.get('area_alvo'):
        h['area_alvo'] = info['area_alvo']
        if info['decisao'] == 'promover' and h.get('promovida'):
            h['resultado'] = f"candidata venceu na area {info['area_alvo']} (ganho {info.get('ganho_area')}, limiar {info.get('limiar')}, {info['pares_fronteira']} pares de fronteira, ganho geral {info.get('ganho_geral')}) e virou vigente"
        else:
            h['resultado'] = f"vigente mantida; area {info['area_alvo']}: ganho {info.get('ganho_area')}, limiar {info.get('limiar')}, {info['pares_fronteira']} pares de fronteira; {info['motivo']}"
        st.setdefault('area_tentativas', []).append({'ciclo': n, 'area': info['area_alvo'], 'versao': pend['vigente'],
                                                     'promovida': bool(h.get('promovida')), 'ganho_area': info.get('ganho_area'), 'quando': C.now_s()})
    C.log(f"ciclo {n}: decisao acumulada {info['decisao']}; {h['resultado']}")
    _fechar_ciclo(C, st, ec, h)

def _fatia(C, st, ec, pend):
    """Uma fatia de coleta. Devolve 'decidida' | 'coletando' | 'parar:<motivo>'."""
    cdir = C.ROOT / ec['dir']
    pend['fatias'] = pend.get('fatias', 0) + 1
    pan, novos = ampliar_painel(C, st, cdir, pend['fatias'])
    ec['comparacao_inicio'] = time.time()
    st['em_curso'] = ec
    st['candidata_pendente'] = pend
    C.jsave(C.EST_P, st)
    cand = (cdir / 'candidata.txt').read_text(encoding='utf-8')
    base = (C.ROOT / st['versoes'][pend['vigente']]).read_text(encoding='utf-8')
    C.log(f"votos acumulados {pend['nome']}: fatia {pend['fatias']}; painel {len(pan)} ({len(novos)} novos)")
    antes = len(estatistica_areas(C, cdir)[0]) if getattr(C, 'SO_FRONTEIRA', False) else len(estatistica_pares(C, cdir)[0])
    while True:
        r, sit = C.comparar(st, cdir, cand, base=base)
        if sit != 'repetir':
            break
    try:
        registrar_falhas(C, cdir, pan)
    except Exception as e:
        C.log(f'cooldown: {e}')
    depois = len(estatistica_areas(C, cdir)[0]) if getattr(C, 'SO_FRONTEIRA', False) else len(estatistica_pares(C, cdir)[0])
    if depois == antes and pend['fatias'] > 0:
        # fatia sem nenhum par novo nao conta para o limite de fatias
        pend['fatias'] -= 1
        pend['fatias_sem_par'] = pend.get('fatias_sem_par', 0) + 1
    if getattr(C, 'SO_FRONTEIRA', False):
        if not pend.get('area_alvo'):
            notas_ = C.notas_da_versao(st, st['vigente'])
            pend['area_alvo'] = min(C.A, key=lambda a: statistics.mean(v[a]['nota'] for v in notas_.values())) if notas_ else 'A2'
        info = avaliar_decisao_area(C, cdir, pend['fatias'], pend['area_alvo'])
    else:
        info = avaliar_decisao(C, cdir, pend['fatias'])
    pend['ultima'] = info; pend['atualizado'] = C.now_s()
    st['candidata_pendente'] = pend
    C.jsave(PEND_P, pend)
    C.jsave(C.EST_P, st)
    C.log(f"votos acumulados {pend['nome']}: {info}")
    if sit == 'interrompida':
        # a fatia nao terminou: nao conta
        if depois != antes:
            pend['fatias'] = max(0, pend['fatias'] - 1)
        st['candidata_pendente'] = pend; C.jsave(C.EST_P, st)
        return 'parar:' + (C.motivo_parada(st) or 'interrompida')
    if info['decisao'] != 'coletar':
        _decidir(C, st, ec, pend, r, info)
        return 'decidida'
    pend_l = C.pendentes_comparacao(cdir)
    disp = [l for l in pend_l if not C.provedor_bloqueado(l.split(':')[0]) and not em_cooldown(C, l)]
    if not disp and info['pares_acumulados'] == antes and not novos:
        return 'parar:cotas'
    if not disp and r.get('encerrada_sem_cota') and not painel_rotativo(C, st, set(pan), pend['fatias'] + 1):
        return 'parar:cotas'
    return 'coletando'

def _nova_pendente(C, st, ec, g):
    cdir = C.ROOT / ec['dir']
    n = ec['ciclo']
    nome = f"c{n:03d}_{g['estrategia']}"
    C.tsave(cdir / 'candidata.txt', g['cand'])
    C.tsave(C.ROOT / 'versoes' / f'cand_{nome}.txt', g['cand'])
    pend = {'nome': nome, 'ciclo': n, 'dir': ec['dir'], 'vigente': st['vigente'], 'estrategia': g['estrategia'],
            'gerador': g.get('gerador'), 'fatias': 0, 'inicio': C.now_s()}
    if g.get('area_alvo'):
        pend['area_alvo'] = g['area_alvo']
    ec['fase'] = 'comparando'
    st['candidata_pendente'] = pend
    C.jsave(C.EST_P, st)
    return pend

def _adotar_em_curso(C, st, ec):
    cdir = C.ROOT / ec['dir']
    n = ec['ciclo']
    nome = f"c{n:03d}_{ec['g']['estrategia']}"
    if (cdir / 'candidata.txt').exists():
        C.tsave(C.ROOT / 'versoes' / f'cand_{nome}.txt', (cdir / 'candidata.txt').read_text(encoding='utf-8'))
    pend = {'nome': nome, 'ciclo': n, 'dir': ec['dir'], 'vigente': ec.get('vigente_antes', st['vigente']),
            'estrategia': ec['g']['estrategia'], 'gerador': ec['g'].get('gerador'), 'fatias': 0,
            'inicio': ec.get('inicio'), 'adotada_de_comparacao_anterior': True}
    st['candidata_pendente'] = pend
    C.jsave(C.EST_P, st)
    C.log(f'comparacao do ciclo {n} adotada pelo mecanismo de votos acumulados')
    return pend

def rodar(C):
    import fcntl
    _init(C)
    instalar_rubrica(C)
    lock = open(C.CICLO / 'ciclo.lock', 'w')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except Exception:
        print('ciclo ja em execucao'); return
    st = C.estado()
    gh = st.setdefault('github', {})
    if gh.get('encerrado'):
        C.log(f"ja encerrado: {gh['encerrado']}; nada a fazer"); print('encerrado:', gh['encerrado']); return
    C.fechar_job_anterior(st)
    if C.minutos_totais(st) >= C.TETO_MIN - C.MARGEM_MIN:
        gh['encerrado'] = f'teto de {int(C.TETO_MIN)} minutos atingido em {C.now_s()}'
        C.registrar_minutos(st); C.jsave(C.EST_P, st); C.consolidar_final(st)
        C.log(gh['encerrado']); return
    C.cotas_dos_registros()
    C.log(f"inicio/retomada (estrategia de saida); vigente {st['vigente']}; pool {len(C.LABELS)}; capazes {len(C.CAPAZES)}; minutos usados {C.minutos_totais(st)}")
    threading.Thread(target=C.vigia_commit, args=([st],), daemon=True).start()
    C.gravar_melhor(st); C.escrever_relatorio(st)
    motivo_saida = None
    erros = 0
    while True:
        m = C.motivo_parada(st)
        if m:
            motivo_saida = m; break
        try:
            vig = st['vigente']
            S = C.stats_versao(st, vig)
            if S['meta'] and C.completa_terminada(st, vig):
                gh['encerrado'] = f'meta atingida em {C.now_s()}'; motivo_saida = 'meta'; break
            C.agendar_reeaval_c063(st)
            ec = st.get('em_curso')
            pend = st.get('candidata_pendente')
            if not ec and not pend and C.reaval_pendentes(st):
                sit_r = C.passo_reeavaliacoes(st)
                if sit_r == 'interrompida':
                    motivo_saida = C.motivo_parada(st) or 'interrompida'; break
                C.gravar_melhor(st); C.escrever_relatorio(st); C.commit_periodico(st)
                continue
            if pend and not ec:
                if pend.get('vigente') != vig:
                    st.pop('candidata_pendente', None); pend = None; C.jsave(C.EST_P, st)
                else:
                    ec = {'ciclo': pend['ciclo'], 'dir': pend['dir'], 'fase': 'comparando', 'vigente_antes': pend['vigente'],
                          'inicio': pend.get('inicio') or C.now_s(),
                          'g': {'gerador': pend.get('gerador'), 'estrategia': pend['estrategia']}}
                    st['em_curso'] = ec; C.jsave(C.EST_P, st)
            if ec and ec.get('fase') == 'comparando' and not pend:
                pend = _adotar_em_curso(C, st, ec)
            if pend and ec and ec.get('fase') == 'comparando':
                if pend.get('vigente') != vig:
                    C.log(f"candidata pendente {pend['nome']} descartada: vigente mudou")
                    st.pop('candidata_pendente', None); st.pop('em_curso', None); C.jsave(C.EST_P, st)
                    continue
                res = _fatia(C, st, ec, pend)
                if res.startswith('parar:'):
                    C.registrar_minutos(st); C.jsave(C.EST_P, st)
                    motivo_saida = res[6:]; break
                if res == 'decidida':
                    C.passo_fundo(st)
                    try:
                        agregar_para10(C, st)
                    except Exception as e:
                        C.log(f'para_10_falta: {e}')
                    C.registrar_minutos(st); C.jsave(C.EST_P, st)
                    C.gravar_melhor(st); C.escrever_relatorio(st); C.commit_periodico(st)
                    if os.environ.get('CICLO_UM_SO'):
                        motivo_saida = 'um ciclo (teste)'; break
                continue
            # ---------- sem candidata pendente: gerar ----------
            if not ec:
                if not C.geradores_disponiveis() and not C.fundo_pendentes(st, vig):
                    motivo_saida = 'cotas'; break
                if not C.geradores_disponiveis():
                    C.passo_fundo(st, max_seg=C.FATIA_FUNDO)
                    C.registrar_minutos(st); C.jsave(C.EST_P, st)
                    if not C.fundo_pendentes(st, vig):
                        motivo_saida = 'cotas'; break
                    continue
                n = C.proximo_numero(st); st['ciclo'] = n
                cdir = C.CICLO / f'ciclo_{n:03d}'; cdir.mkdir(exist_ok=True)
                ec = {'ciclo': n, 'dir': str(cdir.relative_to(C.ROOT)), 'fase': 'gerando', 'vigente_antes': vig, 'inicio': C.now_s()}
                st['em_curso'] = ec; C.jsave(C.EST_P, st)
            n = ec['ciclo']; cdir = C.ROOT / ec['dir']
            if ec['fase'] == 'gerando':
                g = None
                if getattr(C, 'SO_FRONTEIRA', False):
                    try:
                        g = gerar_area(C, st, cdir, n)
                    except Exception as e:
                        C.log(f'geracao por area falhou: {e}')
                        g = {'gerador': None, 'estrategia': 'AREA', 'cand': None}
                    if not g.get('cand') and g.get('rejeitadas'):
                        st.setdefault('area_tentativas', []).append({'ciclo': n, 'area': g.get('area_alvo'), 'versao': vig,
                                                                     'promovida': False, 'rejeitada': True, 'quando': C.now_s()})
                        ec['g'] = {'gerador': g['rejeitadas'][-1]['gerador'], 'estrategia': g['estrategia'], 'rejeitadas': g['rejeitadas']}
                        ec['fase'] = 'rejeitada'
                        C.jsave(C.EST_P, st)
                else:
                    g = C.gerar(st, cdir)
                if ec['fase'] == 'rejeitada':
                    pass
                elif not g.get('cand') and not g.get('gerador'):
                    C.log(f'ciclo {n}: nenhum gerador disponivel agora')
                    st.pop('em_curso', None); st['ciclo'] = n - 1
                    C.jsave(C.EST_P, st)
                    C.passo_fundo(st)
                    if not C.trabalho_disponivel(st):
                        motivo_saida = 'cotas'; break
                    continue
                if ec['fase'] != 'rejeitada' or not ec.get('g'):
                    ec['g'] = {k: g.get(k) for k in ('gerador', 'estrategia', 'estrategia_desc', 'rejeitadas')}
                if ec.get('pacote_rejeitadas'):
                    ec['g']['rejeitadas'] = (ec['g'].get('rejeitadas') or []) + ec['pacote_rejeitadas']
                if ec.get('matriz_rejeitadas'):
                    ec['g']['rejeitadas'] = (ec['g'].get('rejeitadas') or []) + ec['matriz_rejeitadas']
                if g.get('cand'):
                    _nova_pendente(C, st, ec, g)
                    continue
                ec['fase'] = 'rejeitada'
                C.jsave(C.EST_P, st)
            if ec['fase'] == 'rejeitada':
                rej = ec['g'].get('rejeitadas') or []
                h = {'ciclo': n, 'inicio': ec['inicio'], 'vigente_antes': ec['vigente_antes'], 'dir': ec['dir'],
                     'gerador': ec['g'].get('gerador'), 'estrategia': ec['g']['estrategia'],
                     'problemas': [f"{x['gerador']}: " + '; '.join(x['problemas']) for x in rej] or ['candidata rejeitada'],
                     'resultado': 'candidata rejeitada na validação', 'candidata': 'rejeitada'}
                C.log(f'ciclo {n}: candidata rejeitada')
                _fechar_ciclo(C, st, ec, h)
                C.passo_fundo(st)
                C.registrar_minutos(st); C.jsave(C.EST_P, st)
                C.gravar_melhor(st); C.escrever_relatorio(st); C.commit_periodico(st)
            erros = 0
            if os.environ.get('CICLO_UM_SO') and not st.get('candidata_pendente'):
                motivo_saida = 'um ciclo (teste)'; break
            if not C.trabalho_disponivel(st) and not st.get('candidata_pendente'):
                motivo_saida = 'cotas'; break
        except Exception as e:
            erros += 1
            C.log(f'erro no ciclo (estrategia de saida): {e}\n{traceback.format_exc()}')
            if erros >= 3:
                motivo_saida = 'erros repetidos'; break
            time.sleep(30)
    if motivo_saida == 'teto' or (motivo_saida and C.minutos_totais(st) >= C.TETO_MIN - C.MARGEM_MIN and not gh.get('encerrado')):
        gh['encerrado'] = f'teto de {int(C.TETO_MIN)} minutos atingido em {C.now_s()}'
    st['ultima_saida'] = {'motivo': gh.get('encerrado') or motivo_saida, 'quando': C.now_s()}
    C.registrar_minutos(st); C.jsave(C.EST_P, st)
    if gh.get('encerrado'):
        C.consolidar_final(st)
    else:
        try:
            C.montar_xlsx_final(st)
        except Exception as e:
            C.log(f'xlsx: {e}')
        C.gravar_melhor(st); C.escrever_relatorio(st)
    C.registrar_minutos(st); C.jsave(C.EST_P, st)
    C.PARAR['fim_processo'] = True
    C.log(f"fim do job: {st['ultima_saida']['motivo']}; minutos usados {C.minutos_totais(st)}")


# ------------------------------------------------------------------ estrategia so fronteira, meta media 9,5 por area (28/12/2026)
F95_MD = F95_JSON = None
PARES_ALVO_F = 20
PARES_MAX_F = 30
MIN_PARES_CORTE_F = 10
PISO_F = 0.10
QUEDA_MAX_OUTRA = 0.10
CRESCIMENTO_MAX = 250

def _init_f(C):
    global F95_MD, F95_JSON
    F95_MD = C.RES / 'para_9_5.md'
    F95_JSON = C.RES / 'para_9_5.json'

RE_95 = re.compile(r'PARA[_ ]?9[_ ]?5\s*\**\s*\|?\s*\**\s*(A(?:10|[1-9]))\b\s*\**\s*[:|\-]?\s*(.+)', re.I)
LIXO_95 = re.compile(r'mudanca concreta que falta|mudança concreta que falta|PARA_9_5|nenhum relevante|j[áa] atinge|^nenhuma\b|I need to|output', re.I)

def extrair_95(s):
    out = {}
    for t in [x.get('texto') for x in s.get('tentativas', []) if x.get('texto')]:
        for l in t.split(chr(10)):
            m = RE_95.search(l)
            if not m:
                continue
            txt = m.group(2).strip().strip('"').strip()
            if len(txt) >= 12 and not LIXO_95.search(txt):
                out[m.group(1).upper()] = txt[:400]
    return out

def agregar_para95(C, st, consolidar_area=None):
    _init_f(C)
    vig = st['vigente']
    arquivos = []
    rd = st['avaliacoes_completas'].get(vig)
    if rd:
        arquivos += glob.glob(str(C.AVAL / rd / 'modelos' / '*.json'))
    for h in st['historico']:
        if h.get('vigente_antes') == vig and h.get('dir'):
            arquivos += glob.glob(str(C.ROOT / h['dir'] / 'aval' / 'vig' / '*.json'))
    p = st.get('candidata_pendente')
    if p and p.get('vigente') == vig:
        arquivos += glob.glob(str(C.ROOT / p['dir'] / 'aval' / 'vig' / '*.json'))
    por_area = {a: {} for a in C.A}
    respondentes = set()
    for f in arquivos:
        s = C.jload(f, {}) or {}
        lab = s.get('label')
        if not lab or not C.eh_fronteira(lab) or C.incapaz(lab):
            continue
        try:
            C.extrai_valida(s)
        except Exception:
            continue
        if not s.get('valido'):
            continue
        x = extrair_95(s)
        if x:
            respondentes.add(lab)
        for a, txt in x.items():
            por_area[a][lab] = txt
    notas = C.notas_da_versao(st, vig)
    medias = {a: (statistics.mean(v[a]['nota'] for v in notas.values()) if notas else None) for a in C.A}
    res = {'versao': vig, 'quando': C.now_s(), 'avaliadores_fronteira': len(notas), 'responderam_para_9_5': len(respondentes), 'areas': {}}
    L = ['# Para chegar a 9,5 (somente avaliadores de fronteira)', '',
         f"Atualizado em {C.now_s()} (horario de Brasilia). Versao vigente: {vig}. Avaliadores de fronteira: {len(notas)}; com sugestoes PARA_9_5: {len(respondentes)}.", '']
    for a in sorted(C.A, key=lambda a: medias[a] if medias[a] is not None else 0):
        itens = [{'lab': k, 'txt': v} for k, v in sorted(por_area[a].items())]
        grupos = agrupar({it['lab']: {'area': a, 'falta': it['txt'], 'fonte': 'para_9_5'} for it in itens}) if itens else []
        m = medias[a]
        res['areas'][a] = {'media_fronteira': round(m, 3) if m is not None else None,
                           'falta_para_9_5': round(max(0.0, 9.5 - m), 3) if m is not None else None,
                           'sugestoes': len(itens), 'grupos': grupos[:12]}
        L.append(f"## {a} {C.NOMES[a]}: media de fronteira {m:.2f}, falta {max(0.0, 9.5 - m):.2f} para 9,5; {len(itens)} sugestoes" if m is not None else f"## {a}")
        L.append('')
        for g in grupos[:8]:
            L.append(f"- {g['n']} avaliadores: {g['exemplo']}")
        if not grupos:
            L.append('- Ainda sem sugestoes PARA_9_5 nesta area.')
        L.append('')
    C.tsave(F95_MD, chr(10).join(L) + chr(10))
    C.jsave(F95_JSON, res)
    return res

def escolher_area(C, st, res95):
    """Area com maior distancia da media de fronteira para 9,5; pula area cujas duas ultimas tentativas falharam."""
    gaps = {a: (res95['areas'][a]['falta_para_9_5'] or 0) for a in C.A}
    ordem = sorted(C.A, key=lambda a: -gaps[a])
    hist = st.get('area_tentativas', [])
    for a in ordem:
        if gaps[a] <= 0:
            continue
        ult = [h for h in hist if h.get('area') == a and h.get('versao') == st['vigente']][-2:]
        if len(ult) == 2 and all(not h.get('promovida') for h in ult):
            outras = [b for b in ordem if b != a and gaps[b] > 0]
            # so pula se alguma outra area ainda nao falhou duas vezes seguidas
            if any(not (len([h for h in hist if h.get('area') == b and h.get('versao') == st['vigente']][-2:]) == 2 and
                        all(not h.get('promovida') for h in [h for h in hist if h.get('area') == b and h.get('versao') == st['vigente']][-2:])) for b in outras):
                continue
        return a
    return ordem[0]

def gerar_area(C, st, cdir, n):
    base = C.vigente_txt(st)
    try:
        res95 = agregar_para95(C, st)
    except Exception as e:
        C.log(f'para_9_5: {e}'); res95 = {'areas': {a: {'falta_para_9_5': 0, 'grupos': []} for a in C.A}}
        notas = C.notas_da_versao(st, st['vigente'])
        for a in C.A:
            if notas:
                res95['areas'][a]['falta_para_9_5'] = round(max(0.0, 9.5 - statistics.mean(v[a]['nota'] for v in notas.values())), 3)
    area = escolher_area(C, st, res95)
    grupos = res95['areas'].get(area, {}).get('grupos', [])
    sug = chr(10).join(f"- ({g['n']} avaliadores) {g['exemplo']}" for g in grupos[:12])
    if not sug:
        # sem sugestoes PARA_9_5 ainda: usa os defeitos de fronteira da area
        notas = C.notas_da_versao(st, st['vigente'])
        ds = [v[area].get('defeito', '').strip() for v in notas.values()]
        ds = [d for d in ds if d and d.lower() not in ('...', 'nenhum relevante', 'nenhum')]
        sug = chr(10).join('- ' + d[:300] for d in ds[:12]) or '- (sem sugestoes registradas)'
    pedido = f"""Você é um especialista sênior em macroeconomia de crises, sistemas de alerta antecipado, econometria de previsão e revisão sistemática.
Abaixo estão as sugestões de avaliadores de fronteira sobre o que falta para a área {area} ({C.NOMES[area]}) chegar à média 9,5, e o PROMPT DE PESQUISA atual.
TAREFA: consolide essas sugestões e proponha REVISÕES CIRÚRGICAS, em blocos de edição, que fechem essa lacuna da área {area} sem piorar as outras áreas. NÃO reescreva o prompt inteiro: devolva apenas blocos de edição.
Regras:
- Cada trecho a localizar deve ser copiado EXATAMENTE do prompt atual, com pelo menos uma frase inteira.
- Prefira SUBSTITUIR trechos, deixando-os mais precisos e operacionais, em vez de só acrescentar texto. No máximo 6 blocos.
- O prompt final pode crescer no máximo {CRESCIMENTO_MAX} palavras em relação ao atual.
- Não invente estudos, autores, DOIs, URLs ou números (dados, percentuais, anos, limiares) que não estejam no prompt atual. Pode citar nomes de fontes públicas de dados.
- Não inclua mensagens dirigidas a avaliadores, pedidos de nota, nem afirmações sobre a qualidade do texto.
- Não remova seções obrigatórias, blocos B0 a B11, horizontes H0 a H3 e HX, colunas da tabela nem os idiomas de busca.
- Português.

Formato de cada bloco:
<<<SUBSTITUIR
(trecho exato do prompt atual)
===POR
(novo texto que substitui o trecho)
>>>FIM

ou:
<<<INSERIR_DEPOIS
(trecho exato do prompt atual após o qual inserir)
===TEXTO
(texto a inserir)
>>>FIM

=== SUGESTÕES PARA A ÁREA {area} ===
{sug}

=== PROMPT ATUAL ===
{base}
"""
    C.tsave(Path(cdir) / f'sugestoes_{area}.txt', sug)
    rejeitadas = []
    tent = 0
    ordem = [g for g in ordem_geradores(C, st) if g in C.DIAGNOSTICOS or True]
    # consolidadores de fronteira primeiro
    ordem = [g for g in C.DIAGNOSTICOS if g in ordem] + [g for g in ordem if g not in C.DIAGNOSTICOS]
    wb = len(base.split())
    for lab in ordem:
        if tent >= 4 or C.prazo_atingido():
            break
        if lab not in C.BYM or C.provedor_bloqueado(lab.split(':')[0]) or em_cooldown(C, lab):
            continue
        tent += 1
        C.log(f'gerando candidata AREA_{area} com {lab}')
        t, err = C.chamar(lab, pedido, 12000, tentativas=2, espera_cota=False)
        if not t:
            C.log(f'area {area}: {lab} falhou: {err}'); continue
        C.tsave(Path(cdir) / f'resposta_area_{C.safe(lab)}.txt', t)
        cur, aplicados, falhas, nblocos = C.aplicar_edicoes(base, t)
        cand = cur if aplicados else None
        ok, probs = C.validar(cand, base, t, True)
        if not cand and nblocos:
            probs = [f'{nblocos} blocos de edicao, nenhum trecho localizado no prompt atual']
        if cand and len(cand.split()) - wb > CRESCIMENTO_MAX:
            probs = list(probs) + [f'cresceu {len(cand.split()) - wb} palavras (limite {CRESCIMENTO_MAX})']
        if ok and not probs:
            return {'gerador': lab, 'estrategia': f'AREA_{area}', 'estrategia_desc': f'Edicoes cirurgicas para a area {area}',
                    'cand': cand, 'rejeitadas': rejeitadas, 'area_alvo': area}
        rejeitadas.append({'gerador': lab, 'estrategia': f'AREA_{area}', 'problemas': probs})
        C.log(f'candidata de area {area} por {lab} rejeitada: {probs}')
        if cand:
            C.tsave(Path(cdir) / f'rejeitada_area_{C.safe(lab)}.txt', cand)
    return {'gerador': None, 'estrategia': f'AREA_{area}', 'cand': None, 'rejeitadas': rejeitadas, 'area_alvo': area,
            'erro': 'nenhum gerador de fronteira disponivel' if not tent else 'sem candidata valida', 'tentativas': tent}

def estatistica_areas(C, cdir):
    """Pares de fronteira e notas por lado."""
    cdir = Path(cdir)
    pan = C.jload(cdir / 'painel.json', []) or []
    Cv, Vv = {}, {}
    for lab in pan:
        if not C.eh_fronteira(lab):
            continue
        for nome, D in (('cand', Cv), ('vig', Vv)):
            s = C.jload(cdir / 'aval' / nome / (C.safe(lab) + '.json'))
            if s:
                C.extrai_valida(s)
                if s.get('valido'):
                    D[lab] = s['notas']
    pares = sorted(set(Cv) & set(Vv))
    return pares, Cv, Vv

def avaliar_decisao_area(C, cdir, fatias, area):
    pares, Cv, Vv = estatistica_areas(C, cdir)
    n = len(pares)
    info = {'area_alvo': area, 'pares_fronteira': n, 'pares_acumulados': n, 'alvo_pares': PARES_ALVO_F, 'fatias': fatias, 'max_fatias': MAX_FATIAS}
    if n >= 2:
        dt = [Cv[k][area]['nota'] - Vv[k][area]['nota'] for k in pares]
        g = statistics.mean(dt); se = statistics.stdev(dt) / math.sqrt(n)
        por = {a: round(statistics.mean(Cv[k][a]['nota'] - Vv[k][a]['nota'] for k in pares), 3) for a in C.A}
        go = statistics.mean(C.pm(Cv[k]) - C.pm(Vv[k]) for k in pares)
        limiar = max(PISO_F, 2 * se)
        quedas = [a for a in C.A if a != area and por[a] < -QUEDA_MAX_OUTRA]
        info.update({'ganho_area': round(g, 3), 'erro_padrao_area': round(se, 3), 'limiar': round(limiar, 3),
                     'ganho_pareado': round(go, 3), 'ganho_geral': round(go, 3), 'ganho_por_area': por, 'areas_com_queda': quedas})
        ok = g > limiar and not quedas and go >= 0
    else:
        g = None; ok = False
    if n >= MIN_PARES_CORTE_F and g is not None and g <= 0:
        info['decisao'] = 'manter'; info['motivo'] = f'corte rapido: ganho {g:.3f} na area {area} com {n} pares de fronteira'
    elif n >= PARES_ALVO_F and ok:
        info['decisao'] = 'promover'; info['motivo'] = f'area {area} subiu acima do limiar, sem queda relevante nas outras'
    elif n >= PARES_MAX_F or fatias >= MAX_FATIAS:
        info['decisao'] = 'manter'
        info['motivo'] = 'limite de pares ou fatias sem atender aos criterios' + (f"; areas com queda: {', '.join(info.get('areas_com_queda') or [])}" if info.get('areas_com_queda') else '')
    elif n >= PARES_ALVO_F and g is not None and g > 0 and (info.get('areas_com_queda') or info.get('ganho_geral', 0) < 0):
        # ganho na area alvo, mas prejudica outras: continua ate 30 pares para confirmar, depois mantem
        info['decisao'] = 'coletar'; info['motivo'] = 'ganho na area alvo com queda em outra area ou no geral; confirmando'
    else:
        info['decisao'] = 'coletar'; info['motivo'] = f'{n} de {PARES_ALVO_F} pares de fronteira'
    return info
