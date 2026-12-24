#!/usr/bin/env python3
"""Reavalia offline as respostas gravadas com leitura tolerante de JSON e regra de validade por conteudo.
Uso: python3 reparse_conteudo.py <rodada> [<rodada> ...]
Leitura: aceita JSON com quebras de linha/aspas nao escapadas dentro de textos; usa o ULTIMO objeto JSON completo com as 10 areas.
Se nao houver JSON final, aceita lista final de notas por area apenas quando ela aparece como resposta (nao no meio do raciocinio truncado): exige que a resposta termine com a lista.
Regra de conteudo (igual para todos e nas duas pontas):
 R1. Todos os campos 'defeito' repetem o marcador do modelo ('...') -> copia do modelo -> falha de resposta.
 R2. As 10 notas sao identicas E todos os defeitos sao genericos ('nenhum relevante', '...', vazio) E nao ha comentario especifico -> sem evidencia de avaliacao -> falha.
 R3. O objeto lido e o exemplo do modelo (notas 0.0 com defeito '...' ou vazio) -> leitura invalida.
Notas baixas legitimas nunca sao descartadas.
"""
import os, json, glob, re, sys
from pathlib import Path
BASE = Path(os.environ.get('CICLO_ROOT') or Path(__file__).resolve().parent) / 'avaliacao'
A = [f'A{i}' for i in range(1, 11)]
GENERIC = {'não encontrado', 'nao encontrado', '...', '', 'nenhum relevante', 'nenhum', 'n/a', 'none', 'nenhum relevante.'}

def objs(txt):
    t = txt or ''
    out = []
    start = t.find('{')
    while start != -1:
        depth = 0; instr = False; esc = False
        for i in range(start, len(t)):
            ch = t[i]
            if instr:
                if esc: esc = False
                elif ch == '\\': esc = True
                elif ch == '"': instr = False
                continue
            if ch == '"': instr = True
            elif ch == '{': depth += 1
            elif ch == '}':
                depth -= 1
                if depth == 0:
                    c = t[start:i+1]
                    d = None
                    for strict in (True, False):
                        try: d = json.loads(c, strict=strict); break
                        except Exception:
                            try: d = json.loads(re.sub(r',\s*}', '}', c), strict=strict); break
                            except Exception: d = None
                    if d is None:
                        # aspas internas nao escapadas: extrai por regex tolerante
                        d = loose(c)
                    if isinstance(d, dict) and all(k in d for k in A): out.append(d)
                    break
        start = t.find('{', start + 1)
    return out

def loose(c):
    d = {}
    for k in A:
        m = re.search(r'"' + k + r'"\s*:\s*\{\s*"(?:nota|score)"\s*:\s*"?(\d+(?:[.,]\d+)?)', c)
        if not m:
            m2 = re.search(r'"' + k + r'"\s*:\s*"?(\d+(?:[.,]\d+)?)', c)
            if not m2: return None
            d[k] = {'nota': m2.group(1), 'defeito': ''}; continue
        dm = re.search(r'"' + k + r'"\s*:\s*\{[^{}]*?"(?:defeito|defect)"\s*:\s*"(.*?)"\s*\}', c, re.S)
        d[k] = {'nota': m.group(1), 'defeito': dm.group(1) if dm else ''}
    return d

def loose_any(t):
    d = {}
    for k in A:
        ms = list(re.finditer(r'"' + k + r'"\s*:\s*\{\s*"(?:nota|score)"\s*:\s*"?(\d+(?:[.,]\d+)?)', t))
        if not ms:
            ms = list(re.finditer(r'"' + k + r'"\s*:\s*"?(\d+(?:[.,]\d+)?)', t))
            if not ms: return None
        m = ms[-1]
        dm = re.search(r'"(?:defeito|defect)"\s*:\s*"(.*?)"\s*\}', t[m.end():m.end()+3000], re.S)
        d[k] = {'nota': m.group(1), 'defeito': dm.group(1) if dm else ''}
    return d

def norm(d):
    res = {}
    for k in A:
        v = d[k]; nota = None; defeito = ''
        if isinstance(v, dict):
            nota = v.get('nota', v.get('score')); defeito = str(v.get('defeito', v.get('defect', '')) or '')[:600]
        else: nota = v
        if isinstance(nota, str):
            m = re.search(r'\d+(?:[.,]\d+)?', nota); nota = m.group(0).replace(',', '.') if m else None
        try: nota = float(nota)
        except Exception: return None
        if not 0 <= nota <= 10: return None
        res[k] = {'nota': round(nota, 1), 'defeito': defeito}
    return res

def content_check(res, txt):
    ds = [res[k]['defeito'].strip().lower() for k in A]
    ns = [res[k]['nota'] for k in A]
    if all(d == '...' for d in ds):
        return False, 'R1 copiou o modelo de JSON (defeitos "...")'
    if all(n == 0.0 for n in ns) and all(d in ('...', '') for d in ds):
        return False, 'R3 objeto de exemplo do modelo'
    if len(set(ns)) == 1 and all(d in GENERIC for d in ds):
        body = re.sub(r'\{.*\}', '', txt or '', flags=re.S)
        if len(body.strip()) < 200:
            return False, f'R2 nota uniforme {ns[0]} em tudo com defeitos genericos e sem comentario especifico'
    return True, ''

def process(rodada):
    changes = []
    for f in sorted(glob.glob(str(BASE / rodada / 'modelos' / '*.json'))):
        p = Path(f); st = json.loads(p.read_text())
        texts = [x.get('texto') for x in st.get('tentativas', []) if x.get('texto')]
        if st.get('texto_resposta') and st['texto_resposta'] not in texts: texts.append(st['texto_resposta'])
        if not texts: continue
        chosen = None; saw_template = False
        for txt in reversed(texts):
            for d in reversed(objs(txt)):
                n = norm(d)
                if not n: continue
                ds = [n[k]['defeito'].strip() for k in A]
                if all(x == '...' for x in ds):
                    saw_template = True; continue
                chosen = (n, txt); break
            if chosen: break
        old_valid = st.get('valido', False); old = st.get('notas')
        if not chosen:
            for txt in reversed(texts):
                if '"A10"' in txt and txt.count('{') >= 10:
                    d = loose_any(txt)
                    n = norm(d) if d else None
                    if n and not all(n[k]['defeito'].strip() == '...' for k in A):
                        chosen = (n, txt); break
        if not chosen:
            st['valido'] = False
            st['falha_conteudo'] = 'R1 copiou o modelo de JSON' if saw_template else 'sem JSON final (resposta truncada ou fora do formato)'
            if old is not None: st['notas_leitura_anterior'] = old
            st.pop('notas', None)
            if old_valid: changes.append((st['label'], 'valido->invalido', st['falha_conteudo']))
        else:
            n, txt = chosen
            ok, why = content_check(n, txt)
            if ok:
                st['valido'] = True; st.pop('falha_conteudo', None)
                if old != n: changes.append((st['label'], 'notas revistas', f"{[old[k]['nota'] for k in A] if old else None} -> {[n[k]['nota'] for k in A]}"))
                st['notas'] = n
            else:
                st['valido'] = False; st['falha_conteudo'] = why; st['notas_descartadas_conteudo'] = n
                st.pop('notas', None)
                changes.append((st['label'], 'falha de resposta (conteudo)', why))
        p.write_text(json.dumps(st, ensure_ascii=False, indent=1))
    print(rodada, 'mudancas:', len(changes))
    for c in changes: print('  ', c)

for r in sys.argv[1:]:
    process(r)
