#!/usr/bin/env python3
"""Validate the new R3 handoff packet; no Swift native runs or network."""
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
errors=[]
for name in ['Fixtures/R3_TEST_MATRIX.json','Fixtures/SCALAR_NAME_VECTORS.json','Evidence/R2_ARCHIVE_VERIFICATION.json']:
    try:json.loads((ROOT/name).read_text(encoding='utf8'))
    except Exception as e:errors.append(f'JSON invalid {name}: {e}')
try:
    tests=json.loads((ROOT/'Fixtures/R3_TEST_MATRIX.json').read_text())
    if tests['count']!=len(tests['cases']) or len({c['id'] for c in tests['cases']})!=len(tests['cases']):
        errors.append('R3 case count/IDs inconsistent')
    if any(c['status']!='NOT_EXECUTED' for c in tests['cases']):
        errors.append('R3 qualification cases incorrectly marked executed')
    vectors=json.loads((ROOT/'Fixtures/SCALAR_NAME_VECTORS.json').read_text())
    for v in vectors['vectors']:
        if (v['declared'].encode('utf8')==v['requested'].encode('utf8'))!=v['exactUTF8Equal']:
            errors.append('Exact vector mismatch '+v['id'])
except Exception as e:errors.append('Fixture semantic validation failed: '+str(e))
manifest=ROOT/'MANIFEST.sha256'
if not manifest.exists():errors.append('Missing MANIFEST.sha256')
else:
    expected={}
    for line in manifest.read_text(encoding='utf8').splitlines():
        if not line.strip():continue
        try:digest,path=line.split('  ',1)
        except ValueError:errors.append('Bad manifest line');continue
        expected[path]=digest
    actual={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in ROOT.rglob('*') if p.is_file() and p!=manifest and '__pycache__' not in p.parts}
    for path,digest in actual.items():
        if expected.get(path)!=digest:errors.append('Missing/mismatched manifest entry '+path)
    for path in expected:
        if path not in actual:errors.append('Stale manifest entry '+path)
for p in ROOT.rglob('*.md'):
    if p.read_text(encoding='utf8').count('```')%2:
        errors.append('Unbalanced fenced blocks: '+str(p.relative_to(ROOT)))
print(f'R3 packet: {len(list(ROOT.rglob("*")))} total entries; {len(errors)} errors; '+('PASS' if not errors else 'FAIL'))
for e in errors:print('ERROR:',e)
sys.exit(0 if not errors else 1)
