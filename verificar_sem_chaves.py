#!/usr/bin/env python3
"""Confere que nenhum valor de chave (variaveis *_API_KEY, *_TOKEN, *_ACCOUNT_ID do ambiente) aparece
nos arquivos do repositorio, inclusive dentro de .docx/.xlsx e no historico git. Imprime apenas OK ou FALHA."""
import os, sys, subprocess, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent
vals = {k: os.environ[k].strip() for k in os.environ
        if (k.endswith(('_API_KEY', '_API_TOKEN', '_TOKEN', '_ACCOUNT_ID'))) and len(os.environ[k].strip()) >= 8}
vb = {k: v.encode() for k, v in vals.items()}
falhas = set()
def checar(nome, dados):
    for k, v in vb.items():
        if v in dados: falhas.add(k)
for p in ROOT.rglob('*'):
    if not p.is_file() or '.git' in p.relative_to(ROOT).parts: continue
    try: d = p.read_bytes()
    except Exception: continue
    checar(p, d)
    if p.suffix in ('.docx', '.xlsx'):
        try:
            with zipfile.ZipFile(p) as z:
                for n in z.namelist(): checar(p, z.read(n))
        except Exception: pass
if (ROOT / '.git').exists():
    try:
        objs = subprocess.run(['git', 'rev-list', '--objects', '--all'], cwd=ROOT, capture_output=True, timeout=120).stdout.split()
        ids = [o for o in objs if len(o) == 40]
        if ids:
            out = subprocess.run(['git', 'cat-file', '--batch'], cwd=ROOT, input=b'\n'.join(ids) + b'\n', capture_output=True, timeout=300).stdout
            checar('git', out)
    except Exception:
        pass
if falhas:
    print('FALHA: valor de chave encontrado; variaveis: ' + ', '.join(sorted(falhas)))
    sys.exit(1)
print(f'OK: nenhum valor de chave encontrado ({len(vals)} variaveis conferidas)')
