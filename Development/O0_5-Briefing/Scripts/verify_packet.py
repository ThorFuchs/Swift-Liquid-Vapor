#!/usr/bin/env python3
"""Verify local control-tower package documents, JSON and SHA-256 manifest.

Does NOT assert native Swift 6.4/Vapor tests or open network connections.
"""
from pathlib import Path
import hashlib
import json
import sys
ROOT=Path(__file__).resolve().parents[1]
errors=[]
for filename in ['SOURCE_AND_EVIDENCE.json','Fixtures/next_cases.json','Evidence/graph_script_dry_run_validation.json']:
    try:json.loads((ROOT/filename).read_text(encoding='utf-8'))
    except Exception as exc:errors.append(f'{filename}: {exc}')
manifest=ROOT/'MANIFEST.sha256'
if not manifest.exists():errors.append('missing MANIFEST.sha256')
else:
    expected={}
    for line in manifest.read_text(encoding='utf-8').splitlines():
        if not line.strip():continue
        try:digest,path=line.split('  ',1)
        except ValueError:errors.append(f'malformed manifest line {line!r}');continue
        expected[path]=digest
    actual={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in ROOT.rglob('*') if p.is_file() and p != manifest and '__pycache__' not in p.parts}
    for name,digest in actual.items():
        if expected.get(name)!=digest:errors.append(f'missing or changed manifest entry: {name}')
    for name in expected:
        if name not in actual:errors.append(f'missing local file listed in manifest: {name}')
print('Packet verification:',('PASS' if not errors else 'FAIL'),'; files:',len(list(ROOT.rglob('*'))),'entries checked:',len(expected) if manifest.exists() else 0)
for err in errors:print('ERROR',err)
sys.exit(1 if errors else 0)
