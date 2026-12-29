#!/usr/bin/env python3
"""Gera STATUS_NOTAS.md (resumo em portugues das notas do prompt) a partir dos resultados do repositorio.
Somente leitura dos resultados; escreve STATUS_NOTAS.md e status_notas_historico.json.
Todos os numeros vem dos dados. Opcionalmente UMA chamada a uma IA gratuita do pool acrescenta um comentario
qualitativo, que e descartado se contiver numeros. Uso: python3 status_notas.py (STATUS_SEM_IA=1 desliga a chamada a IA)
"""
import json, sys, os, re, statistics, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
import ciclo_melhoria as C   # reaproveita a mesma leitura de notas, regra de validade e lista de fronteira

A = C.A
NOMES = {'A1': 'definição do evento e horizontes 24-48 meses', 'A2': 'macro e ciclos', 'A3': 'monetária, crédito e financeiro',
         'A4': 'fiscal e dívida', 'A5': 'externo, câmbio e commodities', 'A6': 'empresas, famílias e emprego',
         'A7': 'política e instituições', 'A8': 'econometria e validação', 'A9': 'estratégia de busca e cobertura 200+',
         'A10': 'integridade das fontes e clareza de execução'}
META_MIN, META_MEDIA = 9.5, 9.9
HIST_P = ROOT / 'status_notas_historico.json'
OUT_P = ROOT / 'STATUS_NOTAS.md'
BRT = ZoneInfo('America/Sao_Paulo')

def f(x, d=2):
    if x is None: return '-'
    return f'{x:.{d}f}'.replace('.', ',')

def sinal(x, d=2):
    if x is None: return '-'
    return ('+' if x > 0 else '') + f(x, d)

def coletar():
    st = C.estado()
    vig = st['vigente']
    S = C.stats_versao(st, vig)
    notas = C.notas_da_versao(st, vig)
    H = st.get('historico', [])
    return st, vig, S, notas, H

def estrategia_regras(st, vig, S, notas, H):
    L = []
    areas = sorted(A, key=lambda a: S['por_area'][a]['media'])
    fracas = areas[:3]
    L.append('**1. Onde estão as maiores distâncias.** As áreas com menor média são ' +
             '; '.join(f"{a} ({NOMES[a]}), média {f(S['por_area'][a]['media'])}, faltam {f(META_MEDIA - S['por_area'][a]['media'])} para 9,9" for a in fracas) +
             '. As próximas candidatas devem concentrar as mudanças nessas áreas, sem perder o que já foi ganho nas demais.')
    # avaliadores que puxam a minima
    zeros = []
    baixos = []
    for k, v in notas.items():
        ns = [v[a]['nota'] for a in A]
        if any(x == 0 for x in ns):
            zeros.append((k, sum(1 for x in ns if x == 0), round(statistics.mean(ns), 2)))
        baixos.append((round(statistics.mean(ns), 2), k, min(ns)))
    baixos.sort()
    com_alguma = sum(1 for v in notas.values() if min(v[a]['nota'] for a in A) < META_MIN)
    txt = f"**2. A nota mínima é o obstáculo mais duro.** {com_alguma} dos {len(notas)} avaliadores válidos deram nota abaixo de 9,5 em pelo menos uma área. "
    if zeros:
        txt += 'Deram zero: ' + '; '.join(f"{k} (zero em {z} de 10 áreas, média {f(m)})" for k, z, m in zeros) + '. '
    txt += ('Os avaliadores com menor média são ' + '; '.join(f"{k} ({f(m)})" for m, k, _ in baixos[:5]) + '. '
            'Desde 27/12/2026 vale a regra de saneamento decidida pelo usuário: avaliadores que não são de fronteira e deram 0 ou nota até 5 em qualquer área da versão vigente ficam fora do painel; avaliadores de fronteira nunca são cortados. Entre os que ficaram, a mínima de 9,5 só será atingida se os mais severos mudarem de opinião diante de um texto melhor. '
            'Vale ler os defeitos que eles apontam e verificar se são procedentes e corrigíveis no texto; se forem apenas rigor idiossincrático de modelos pequenos, a meta de mínima pode ser inalcançável e isso deve ser dito com clareza.')
    L.append(txt)
    # estagnacao
    promos = [h for h in H if h.get('promovida')]
    ult = promos[-1]['ciclo'] if promos else 0
    depois = [h for h in H if h['ciclo'] > ult]
    comp = [h for h in depois if h.get('comparacao') and h['comparacao'].get('ganho_pareado') is not None]
    rej = [h for h in depois if 'rejeitada' in (h.get('resultado') or '')]
    insuf = [h for h in comp if (h['comparacao'].get('pares') or 0) < 12]
    melhor = max(comp, key=lambda h: h['comparacao']['ganho_pareado']) if comp else None
    txt = f"**3. Estagnação.** A última troca de versão foi no ciclo {ult} ({promos[-1]['promovida'] if promos else 'v2'}). "
    txt += f"Desde então houve {len(depois)} ciclos: {len(rej)} candidatas rejeitadas na validação e {len(comp)} comparadas às cegas, das quais {len(insuf)} terminaram com menos de 12 pares válidos. "
    if melhor:
        txt += f"O melhor ganho pareado nesse período foi {sinal(melhor['comparacao']['ganho_pareado'], 3)} (ciclo {melhor['ciclo']}, estratégia {melhor.get('estrategia')}, {melhor['comparacao'].get('pares')} pares). "
    if len(depois) >= 10:
        txt += 'Como nenhuma candidata superou a vigente por mais que o ruído (0,17) com pares suficientes, a estagnação está confirmada. '
    L.append(txt)
    # recomendacoes
    R = []
    if depois and len(rej) / max(1, len(depois)) > 0.5:
        R.append(f"Reduzir as rejeições na validação ({len(rej)} de {len(depois)} ciclos): pedir aos geradores alterações por blocos de substituição sobre o texto vigente, em vez do texto inteiro, e aceitar marcadores de fim em formatos variados, mantendo as mesmas checagens de seções, números e integridade.")
    if insuf:
        R.append(f"Garantir pares suficientes: {len(insuf)} comparações ficaram abaixo de 12 pares, muitas por falta de cota ou limite de tempo. Dar prioridade de cota aos avaliadores do painel e repetir com o mesmo painel as candidatas que tiveram ganho positivo com poucos pares.")
    if melhor and melhor['comparacao']['ganho_pareado'] > 0 and (melhor['comparacao'].get('pares') or 0) < 12:
        R.append(f"Reavaliar a candidata do ciclo {melhor['ciclo']} ({melhor.get('estrategia')}), que teve ganho positivo com pares insuficientes.")
    R.append('Nova estratégia em vigor desde 27/12/2026: em vez de reescrever o texto inteiro, um modelo de fronteira gratuito diagnostica os defeitos concretos das áreas mais fracas e os geradores propõem revisões cirúrgicas em blocos de edição, aplicadas por código sobre a versão vigente, preservando o restante. Os blocos são aceitos em formatos variados. Uma candidata com ganho positivo e menos de 12 pares é reavaliada com o mesmo painel antes de ser descartada, e a candidata do ciclo 63 é reavaliada com o painel ampliado e a regra de corte.')
    R.append('Mudar de família de estratégia: em vez de reescrever o texto inteiro, fazer revisões cirúrgicas dirigidas aos defeitos concretos mais citados nas áreas ' + ', '.join(fracas) + ', preservando o restante da versão vigente.')
    R.append('Pedir aos modelos de fronteira gratuitos um diagnóstico dos defeitos apontados pelos avaliadores mais severos, e transformar cada defeito procedente em uma instrução verificável do prompt.')
    R.append('Manter a comparação às cegas, com os mesmos avaliadores, ordem alternada e a mesma regra de validade, e só trocar a vigente quando o ganho pareado superar o ruído.')
    L.append('**4. Caminhos recomendados.**\n' + '\n'.join(f'- {r}' for r in R))
    return '\n\n'.join(L), zeros, baixos

def comentario_ia(resumo_numerico, estrategia):
    """UMA chamada a uma IA gratuita. Devolve (texto, modelo) ou (None, motivo)."""
    try:
        import free_pool
    except Exception as e:
        return None, 'pool indisponível'
    pool = free_pool.get_pool()
    bym = {f'{m.provider}:{m.model}': m for m in pool.models}
    ordem = ['regolo:gpt-oss-120b', 'mistral:ministral-14b-latest', 'cohere:command-a-03-2025', 'sealion:aisingapore/Nemotron-SEA-LION-v4.8-120B-A12B',
             'gemini:gemini-3-flash-preview', 'zai:glm-4.7-flash']
    lab = next((l for l in ordem if l in bym), None)
    if not lab: return None, 'nenhum modelo gratuito disponível'
    pedido = ("Você é consultor de metodologia de pesquisa. Abaixo estão o resumo das notas de um prompt de coleta de estudos e uma estratégia calculada por regras. "
              "Escreva em português, em um único parágrafo de até 90 palavras, um comentário qualitativo sobre a estratégia para chegar às metas. "
              "NÃO escreva nenhum número, algarismo, data ou porcentagem. Não invente fatos.\n\n=== RESUMO ===\n" + resumo_numerico +
              "\n\n=== ESTRATÉGIA POR REGRAS ===\n" + estrategia)
    try:
        m = bym[lab]
        pool._pace_provider(m.provider)
        t = pool._call(m, [{'role': 'user', 'content': pedido}], False, 3000)
    except Exception:
        return None, f'{lab} falhou'
    if not t or not t.strip(): return None, f'{lab} sem resposta'
    t = re.sub(r'<think>.*?</think>', '', t, flags=re.S).strip()
    t = t.split('</think>')[-1].strip()
    if re.search(r'\d', t): return None, f'{lab} respondeu com números; comentário descartado'
    if len(t) < 40: return None, f'{lab} resposta curta demais'
    return t[:1200], lab

def main():
    agora = datetime.datetime.now(BRT)
    st, vig, S, notas, H = coletar()
    hist = []
    if HIST_P.exists():
        try: hist = json.loads(HIST_P.read_text())
        except Exception: hist = []
    ant = hist[-1] if hist else None
    estrat, zeros, baixos = estrategia_regras(st, vig, S, notas, H)

    snap = {'quando': agora.strftime('%d/%m/%Y %H:%M'), 'ciclo': st.get('ciclo'), 'vigente': vig, 'n': S['n'],
            'fronteira': S['fronteira_n'], 'media': S['todas']['media'], 'mediana': S['todas']['mediana'], 'minima': S['todas']['minima'],
            'areas': {a: S['por_area'][a]['media'] for a in A}}

    L = []
    L.append('# Status das notas do prompt de coleta de estudos\n')
    L.append(f"Atualizado em {agora.strftime('%d/%m/%Y %H:%M')} (horário de Brasília). Este resumo é gerado automaticamente pelo GitHub a cada 12 horas, sem custo.\n")
    L.append('Meta atual (desde 28/12/2026, por decisão do usuário): média de pelo menos 9,5 em cada área, contando somente os avaliadores de fronteira. A meta anterior (mínima 9,5 e média 9,9 em cada área, todos os avaliadores) foi substituída. Os avaliadores não conhecem as metas.\n')
    # ---- regua objetiva (29/12/2026) ----
    try:
        rr = ROOT / 'regua' / 'resumo_regua.json'
        er = ROOT / 'ciclo' / 'regua' / 'estado_regua.json'
        L.append('## Régua objetiva (checklist de exigências)\n')
        L.append('Desde 29/12/2026, por decisão do usuário, a nota não é mais uma impressão geral de 0 a 10. Há uma lista fixa e congelada de 100 exigências (10 por área, arquivo regua/exigencias_v1.json), derivada da tarefa de coleta de estudos e não do conteúdo da versão vigente. Cada avaliador de fronteira marca cada exigência como ATENDIDA, PARCIAL ou AUSENTE e cita o trecho que comprova; o código confere se a citação existe no texto, e citação não encontrada, ou tirada apenas da seção final de matriz de conformidade, conta como AUSENTE. A nota da área é 10 vezes (atendidas + metade das parciais) dividido pelo total de exigências da área. As notas da régua nova NÃO são comparáveis com as notas antigas. A meta continua sendo média de pelo menos 9,5 em cada área entre os avaliadores de fronteira, agora com pelo menos 20 avaliadores de fronteira completos.\n')
        falha = ROOT / 'regua' / 'FALHA_REGUA.txt'
        if falha.exists():
            L.append('**Falha na régua objetiva registrada:** ' + falha.read_text().strip()[:300] + '\n')
        if rr.exists() or er.exists():
            est = json.loads(er.read_text()) if er.exists() else {}
            res = json.loads(rr.read_text()) if rr.exists() else {}
            S2 = res.get('stats') or {}
            L.append(f"- Versão vigente na régua nova: **{est.get('vigente', '-')}**; avaliadores de fronteira completos: **{S2.get('n', 0)}**; média geral: **{f(S2.get('media_geral'))}**")
            cal = est.get('calibracao') or {}
            meta_ok = bool(S2.get('meta')) and not cal.get('regua_facil_demais')
            L.append(f"- Meta atingida na régua nova: **{'sim' if meta_ok else 'não'}**\n")
            if S2.get('por_area'):
                L.append('| Área | média (régua nova) | falta para 9,5 |')
                L.append('|---|---|---|')
                for a in A:
                    pa = S2['por_area'].get(a, {})
                    L.append(f"| {a} | {f(pa.get('media'))} | {f(pa.get('falta'))} |")
                L.append('')
            mp = S2.get('mais_perdidas') or []
            if mp:
                L.append('Exigências mais perdidas (perda média: 1 = ausente, 0,5 = parcial):\n')
                for k, pv, n_ in mp[:10]:
                    L.append(f"- {k}: {f(pv)} ({n_} avaliadores)")
                L.append('')
            L.append(f"Calibração: {cal.get('situacao', 'pendente')}.\n")
            for v, x in (cal.get('resultados') or {}).items():
                L.append(f"- {v}: {x.get('n')} avaliadores completos, média geral {f(x.get('media_geral'))}")
            if cal.get('concordancia_media'):
                L.append('- Concordância média entre avaliadores por exigência: ' + ', '.join(f"{v} {f(x)}" for v, x in cal['concordancia_media'].items()))
            if cal.get('alertas'):
                L.append('\n**Alerta:** ' + '; '.join(cal['alertas']) + '. Enquanto houver alerta, a meta não é declarada atingida.')
            L.append('')
            pe = est.get('pendente')
            if pe:
                u = pe.get('ultima') or {}
                L.append(f"Candidata pendente na régua nova: {pe.get('nome')}, área {pe.get('area')}, {u.get('pares_fronteira', 0)} pares de fronteira de {u.get('alvo_pares', 20)}.\n")
        else:
            L.append('A régua nova ainda não rodou.\n')
    except Exception as e:
        L.append(f'_Seção da régua objetiva indisponível ({type(e).__name__})._\n')
    L.append('## Resultados da régua antiga (impressão geral de 0 a 10, apenas histórico)\n')
    L.append('## Situação atual\n')
    L.append(f"- Melhor versão vigente: **{vig}**")
    L.append(f"- Ciclo atual: **{st.get('ciclo')}** (ciclos concluídos registrados: {len(H)})")
    ec = st.get('em_curso')
    if ec: L.append(f"- Ciclo em andamento: {ec.get('ciclo')} (fase: {ec.get('fase')}, início {ec.get('inicio')})")
    L.append(f"- Avaliadores de fronteira válidos (só eles contam agora): **{S['n']}**")
    t = S['todas']
    L.append(f"- Todas as notas: média **{f(t['media'])}**, mediana **{f(t['mediana'])}**, mínima **{f(t['minima'])}**")
    L.append(f"- Meta atingida: **{'sim' if S['meta'] else 'não'}**\n")
    L.append('## Notas por área\n')
    L.append('| Área | Descrição | n | média | mediana | mínima | n fronteira | média fronteira | falta para média 9,5 |')
    L.append('|---|---|---|---|---|---|---|---|')
    for a in A:
        p = S['por_area'][a]
        abaixo = sum(1 for v in notas.values() if v[a]['nota'] < META_MIN)
        L.append(f"| {a} | {NOMES[a]} | {p['n']} | {f(p['media'])} | {f(p['mediana'])} | {f(p['minima'])} | {p['n_fronteira']} | {f(p['media_fronteira'])} | {f(max(0, 9.5 - p['media'])) if p['media'] is not None else '-'} |")
    L.append('')
    L.append('## Meta: média 9,5 por área (somente fronteira)\n')
    L.append('| Área | média de fronteira | falta para 9,5 | atingiu |')
    L.append('|---|---|---|---|')
    for a in A:
        m_ = S['por_area'][a]['media']
        L.append(f"| {a} | {f(m_)} | {f(max(0, 9.5 - m_)) if m_ is not None else '-'} | {'sim' if m_ is not None and m_ >= 9.5 else 'não'} |")
    L.append('')
    try:
        fj = ROOT / 'resultado' / 'para_9_5.json'
        if fj.exists():
            d95 = json.loads(fj.read_text())
            L.append(f"Sugestões 'para chegar a 9,5' dos avaliadores de fronteira: {d95.get('responderam_para_9_5', 0)} responderam (versão {d95.get('versao')}). Arquivo: resultado/para_9_5.md.")
            for a in sorted(A, key=lambda a: -(d95['areas'].get(a, {}).get('falta_para_9_5') or 0))[:3]:
                gs = d95['areas'].get(a, {}).get('grupos') or []
                if gs:
                    L.append(f"- {a}: " + ' / '.join(g['exemplo'][:200] for g in gs[:2]))
            L.append('')
    except Exception:
        pass
    L.append('## Distância até as metas (referência antiga)\n')
    falta_media = [a for a in A if S['por_area'][a]['media'] is None or S['por_area'][a]['media'] < META_MEDIA]
    falta_min = [a for a in A if S['por_area'][a]['minima'] is None or S['por_area'][a]['minima'] < META_MIN]
    L.append(f"- Áreas com média abaixo de 9,9: {len(falta_media)} de 10" + (f" ({', '.join(falta_media)})" if falta_media else ''))
    L.append(f"- Áreas com mínima abaixo de 9,5: {len(falta_min)} de 10" + (f" ({', '.join(falta_min)})" if falta_min else ''))
    if t['media'] is not None:
        L.append(f"- Média geral: {f(t['media'])}, faltam {f(max(0, META_MEDIA - t['media']))} para 9,9\n")
    L.append('## Tendência em relação ao status anterior\n')
    if ant:
        L.append(f"Status anterior: {ant['quando']} (Brasília), ciclo {ant['ciclo']}, versão {ant['vigente']}.\n")
        L.append('| Indicador | anterior | atual | diferença |')
        L.append('|---|---|---|---|')
        L.append(f"| média geral | {f(ant['media'])} | {f(t['media'])} | {sinal(t['media'] - ant['media']) if t['media'] is not None and ant['media'] is not None else '-'} |")
        L.append(f"| mínima geral | {f(ant['minima'])} | {f(t['minima'])} | {sinal(t['minima'] - ant['minima']) if t['minima'] is not None and ant['minima'] is not None else '-'} |")
        L.append(f"| avaliadores válidos | {ant['n']} | {S['n']} | {S['n'] - ant['n']:+d} |")
        for a in A:
            a0, a1 = ant['areas'].get(a), S['por_area'][a]['media']
            L.append(f"| média {a} | {f(a0)} | {f(a1)} | {sinal(a1 - a0) if a0 is not None and a1 is not None else '-'} |")
        if ant['vigente'] != vig:
            L.append(f"\nA versão vigente mudou de {ant['vigente']} para {vig}.")
    else:
        L.append('Este é o primeiro status; a tendência aparecerá a partir do próximo.')
    L.append('')
    L.append('## Comparações pareadas recentes (candidata contra vigente, às cegas)\n')
    L.append('| Ciclo | Quando | Estratégia | Vigente antes | Pares | Média vigente | Média candidata | Ganho pareado | Resultado |')
    L.append('|---|---|---|---|---|---|---|---|---|')
    for h in H[-10:]:
        c = h.get('comparacao') or {}
        L.append(f"| {h.get('ciclo')} | {h.get('inicio', '')} | {h.get('estrategia', '')} | {h.get('vigente_antes', '')} | {c.get('pares', '-')} | {f(c.get('media_vig'))} | {f(c.get('media_cand'))} | {sinal(c.get('ganho_pareado'), 3) if c.get('ganho_pareado') is not None else '-'} | {h.get('resultado', '')} |")
    promos = [h for h in H if h.get('promovida')]
    L.append('')
    L.append('Versões promovidas: ' + ('; '.join(f"{h['promovida']} (ciclo {h['ciclo']}, ganho pareado {sinal(h.get('comparacao', {}).get('ganho_pareado'), 3)})" for h in promos) if promos else 'nenhuma além da v2') + '\n')
    cortes = C.cortes_painel(st)
    brutas = C.notas_brutas_da_versao(st, vig)
    L.append('## Estratégia de saída do platô: candidata pendente e "para dar 10, falta"\n')
    try:
        pend = st.get('candidata_pendente')
        if pend:
            u = pend.get('ultima') or {}
            L.append(f"- Candidata pendente: **{pend.get('nome')}** (estratégia {pend.get('estrategia')}, gerada por {pend.get('gerador')}), comparada contra {pend.get('vigente')}")
            L.append(f"- Pares válidos acumulados: **{u.get('pares_acumulados', 0)}** de {u.get('alvo_pares', 30)}; fatias de coleta: {pend.get('fatias', 0)} de {u.get('max_fatias', 5)}")
            if u.get('ganho') is not None:
                L.append(f"- Ganho pareado acumulado: {sinal(u.get('ganho'), 3)}; limiar de decisão: {f(u.get('limiar'), 3)} (o maior entre 0,17 e 2 erros-padrão); situação: {u.get('decisao', '-')} ({u.get('motivo', '')})")
            L.append('- Enquanto a candidata junta votos, nenhuma candidata nova é gerada: a cota gratuita vai para completar os pares.')
        else:
            L.append('- Nenhuma candidata pendente juntando votos agora.')
        L.append('')
        fj = ROOT / 'resultado' / 'para_10_falta.json'
        if fj.exists():
            d = json.loads(fj.read_text())
            L.append(f"'Para dar 10, falta': {d.get('diretas', 0)} avaliadores responderam a linha pedida; {d.get('total', 0) - d.get('diretas', 0)} complementados pelo defeito registrado na pior área (versão {d.get('versao')}, {d.get('quando')}). Itens mais repetidos:\n")
            for g in (d.get('grupos') or [])[:8]:
                L.append(f"- {g['area']} ({g['n']} avaliadores): {g['exemplo'][:300]}")
            L.append('')
        else:
            L.append("'Para dar 10, falta': ainda não agregado.\n")
    except Exception as e:
        L.append(f'_Seção indisponível ({type(e).__name__})._\n')
    L.append('## Revisão por trechos\n')
    L.append('Desde 27/12/2026, por decisão do usuário: todos os modelos gratuitos, inclusive os de memória curta que não conseguem ler o prompt inteiro, revisam um trecho da versão vigente e apontam defeitos concretos por área. Um modelo de fronteira gratuito consolida os apontamentos, descarta o que não procede e entrega a lista aos geradores de revisões cirúrgicas. Essa revisão não dá nota: a pontuação continua só com quem lê o prompt inteiro. Arquivos em resultado/revisao_trechos/.\n')
    pasta_rev = ROOT / 'resultado' / 'revisao_trechos'
    revs = sorted(pasta_rev.glob('ciclo_*/resumo.json')) if pasta_rev.exists() else []
    if revs:
        rr = json.loads(revs[-1].read_text(encoding='utf-8'))
        L.append(f"- Última revisão: {rr.get('ciclo')}, versão {rr.get('versao')}, em {rr.get('quando')} (Brasília)")
        L.append(f"- Modelos participantes (apontaram defeitos no formato pedido): {rr.get('participantes')} de {rr.get('modelos_no_pool')} do pool; desses, de memória curta: {rr.get('participantes_memoria_curta')}")
        L.append(f"- Trechos: {rr.get('trechos_curtos')} curtos para modelos de memória curta e {rr.get('trechos_longos')} longos para os demais; consolidação por {rr.get('consolidador')}\n")
        cp = revs[-1].parent / 'consolidado.txt'
        if cp.exists():
            linhas_c = [l.strip() for l in cp.read_text(encoding='utf-8').splitlines() if l.strip()]
            L.append('Principais defeitos consolidados:\n')
            for l in linhas_c[:10]:
                L.append('- ' + l[:400])
            L.append('')
    else:
        L.append('Ainda não houve revisão por trechos.\n')
    L.append('## Saneamento do painel\n')
    L.append('Regra em vigor desde 27/12/2026, por decisão do usuário: sai do painel o avaliador que não é de fronteira e deu 0 ou nota até 5 em qualquer área da versão vigente. Avaliadores de fronteira nunca são cortados. A regra vale para as estatísticas e para os votos das comparações pareadas, e é recalculada quando entram notas novas. Lista em avaliadores_excluidos.json.\n')
    L.append(f"- Modelos no pool: {len(C.LABELS)}; capazes de ler o prompt inteiro: {len(C.CAPAZES)}")
    L.append(f"- Avaliadores válidos antes do saneamento: {len(brutas)}; excluídos pela regra: {len(cortes)}; avaliadores válidos no painel saneado: {len(notas)}\n")
    if cortes:
        L.append('| Avaliador excluído | menor nota | média | áreas com nota até 5 |')
        L.append('|---|---|---|---|')
        for k, c in sorted(cortes.items()):
            L.append(f"| {k} | {f(c['menor_nota'])} | {f(c['media'])} | {', '.join(f'{a} ({f(v)})' for a, v in c['areas_ate_5'].items())} |")
        L.append('')
    L.append('## Avaliadores que deram zero\n')

    if zeros:
        for k, z, m in zeros:
            L.append(f"- {k}: zero em {z} de 10 áreas (média {f(m)})")
    else:
        L.append('- Nenhum avaliador válido deu zero.')
    L.append('')
    L.append('## Estratégia para chegar às metas\n')
    L.append(estrat + '\n')
    if os.environ.get('STATUS_SEM_IA') != '1':
        resumo = f"versão {vig}; avaliadores {S['n']}; média geral {t['media']}; mínima {t['minima']}; " + '; '.join(f"{a} média {S['por_area'][a]['media']}" for a in A)
        txt, info = comentario_ia(resumo, estrat)
        if txt:
            L.append(f"Comentário complementar de uma IA gratuita ({info}), sem números:\n")
            L.append('> ' + txt.replace('\n', ' ') + '\n')
            snap['ia'] = info
        else:
            L.append(f"_Comentário complementar de IA gratuita não incluído ({info}); a estratégia acima foi calculada por regras a partir dos dados._\n")
            snap['ia'] = 'não incluído: ' + str(info)
    L.append('## Histórico dos status\n')
    L.append('| Quando (Brasília) | Ciclo | Versão | Avaliadores | Média | Mediana | Mínima |')
    L.append('|---|---|---|---|---|---|---|')
    for s in (hist + [snap])[-10:]:
        L.append(f"| {s['quando']} | {s['ciclo']} | {s['vigente']} | {s['n']} | {f(s['media'])} | {f(s['mediana'])} | {f(s['minima'])} |")
    L.append('')
    OUT_P.write_text('\n'.join(L), encoding='utf-8')
    hist.append(snap)
    HIST_P.write_text(json.dumps(hist[-60:], ensure_ascii=False, indent=1), encoding='utf-8')
    print(f"STATUS_NOTAS.md gravado: versao {vig}, ciclo {st.get('ciclo')}, n {S['n']}, media {t['media']}, minima {t['minima']}")

if __name__ == '__main__':
    main()
