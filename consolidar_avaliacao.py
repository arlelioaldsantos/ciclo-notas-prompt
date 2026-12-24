#!/usr/bin/env python3
"""Consolida as avaliacoes por area. Uso: python3 consolidar_avaliacao.py <rodada> [<rodada_comparar> ...]
Gera avaliacao/<rodada>/resumo.json e imprime resumo curto."""
import os, json, sys, glob, statistics, re
from pathlib import Path
BASE = Path(os.environ.get('CICLO_ROOT') or Path(__file__).resolve().parent) / 'avaliacao'
AREAS = [f'A{i}' for i in range(1, 11)]
FRONTIER = ('gemini-4', 'gemini-helium', 'gemini-3.8', 'gemini-3.7', 'gemini-3.6', 'gemini-3.5-flash', 'mistral-large-4',
            'kimi-k3', 'nemotron-3-ultra', 'nemotron-3.5-super', 'step-5', 'minimax-m3', 'glm-5.3', 'glm-latest', 'glm-4.7',
            'qwen4', 'qwen3.8', 'gpt-oss-120b', 'command-a', 'gemma-4-31b', 'llama-3.3-70b', '70b', 'gpt-6', 'deepseek-v4')
def is_frontier(m):
    return any(p in m for p in FRONTIER) and 'lite' not in m

def load(rodada):
    out = {}
    for f in glob.glob(str(BASE / rodada / 'modelos' / '*.json')):
        st = json.loads(Path(f).read_text())
        out[st['label']] = st
    return out

def stats(vals):
    if not vals: return None
    return {'n': len(vals), 'media': round(statistics.mean(vals), 3), 'mediana': round(statistics.median(vals), 2), 'minima': min(vals), 'maxima': max(vals)}

def summarize(rodada, subset=None):
    data = load(rodada)
    valid = {k: v for k, v in data.items() if v.get('valido') and (subset is None or k in subset)}
    res = {'rodada': rodada, 'avaliadores_validos': len(valid), 'por_area': {}, 'geral_por_modelo': {}}
    for k, v in valid.items():
        res['geral_por_modelo'][k] = round(statistics.mean(v['notas'][a]['nota'] for a in AREAS), 3)
    allnotes = []
    for a in AREAS:
        vals = [v['notas'][a]['nota'] for v in valid.values()]
        allnotes += vals
        res['por_area'][a] = stats(vals)
        fv = [v['notas'][a]['nota'] for v in valid.values() if is_frontier(v['model'])]
        res['por_area'][a + '_fronteira'] = stats(fv)
    res['todas_notas'] = stats(allnotes)
    gm = list(res['geral_por_modelo'].values())
    res['media_por_modelo'] = stats(gm)
    res['fronteira_validos'] = sum(1 for v in valid.values() if is_frontier(v['model']))
    if gm:
        res['modelos_com_media_abaixo_9_5'] = sum(1 for x in gm if x < 9.5)
        res['modelos_com_alguma_area_abaixo_9_5'] = sum(1 for v in valid.values() if min(v['notas'][a]['nota'] for a in AREAS) < 9.5)
    return res, valid

def main():
    rodada = sys.argv[1]
    res, valid = summarize(rodada)
    (BASE / rodada / 'resumo.json').write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(f"{rodada}: validos {res['avaliadores_validos']} (fronteira {res['fronteira_validos']})")
    for a in AREAS:
        s = res['por_area'][a]; f = res['por_area'][a + '_fronteira']
        if s: print(f"  {a}: media {s['media']} mediana {s['mediana']} min {s['minima']} n {s['n']} | fronteira " + (f"media {f['media']} min {f['minima']} n {f['n']}" if f else '-'))
    t = res['todas_notas']
    if t: print(f"  TODAS as notas: media {t['media']} mediana {t['mediana']} min {t['minima']} n {t['n']}")
    m = res['media_por_modelo']
    if m: print(f"  Media por modelo: media {m['media']} mediana {m['mediana']} min {m['minima']} | modelos com media<9,5: {res['modelos_com_media_abaixo_9_5']} | com alguma area<9,5: {res['modelos_com_alguma_area_abaixo_9_5']}")
    for other in sys.argv[2:]:
        ov = {k for k, v in load(other).items() if v.get('valido')}
        common = set(valid) & ov
        a1, _ = summarize(rodada, common); a2, _ = summarize(other, common)
        print(f"  comparacao pareada {other} -> {rodada} (n comum {len(common)})")
        if common:
            print(f"    todas as notas: {a2['todas_notas']['media']} -> {a1['todas_notas']['media']} | minima {a2['todas_notas']['minima']} -> {a1['todas_notas']['minima']} | media por modelo min {a2['media_por_modelo']['minima']} -> {a1['media_por_modelo']['minima']}")
            for a in AREAS:
                print(f"    {a}: {a2['por_area'][a]['media']} -> {a1['por_area'][a]['media']} (min {a2['por_area'][a]['minima']} -> {a1['por_area'][a]['minima']})")
    # defeitos mais citados por area (trechos curtos)
    if '--defeitos' in sys.argv:
        for a in AREAS:
            ds = sorted(((v['notas'][a]['nota'], k, v['notas'][a]['defeito']) for k, v in valid.items()), key=lambda x: x[0])[:4]
            print(f"  defeitos {a}:")
            for n, k, d in ds: print(f"    [{n}] {k.split(':')[0]}: {d[:220]}")
if __name__ == '__main__':
    main()
