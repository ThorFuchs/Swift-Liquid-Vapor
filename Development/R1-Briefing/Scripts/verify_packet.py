#!/usr/bin/env python3
"""Verify local R1 handoff integrity and fixture metadata; NOT a Swift/Vapor test."""
import hashlib, json, pathlib, sys
root=pathlib.Path(__file__).resolve().parents[1]
manifest=root/'MANIFEST.sha256';errs=[];checked=0
for line in manifest.read_text(encoding='utf-8').splitlines():
 if not line.strip():continue
 parts=line.split('  ',1)
 if len(parts)!=2:errs.append('bad manifest format');continue
 digest,name=parts
 file=root/name
 if not file.is_file():errs.append(f'missing {name}');continue
 if hashlib.sha256(file.read_bytes()).hexdigest()!=digest:errs.append(f'mismatch {name}')
 else:checked+=1
for name in ['TEST_PLAN.json','SOURCE_PINS.json','EVIDENCE_AUDIT.json']:
 try:j=json.loads((root/name).read_text(encoding='utf-8'))
 except Exception as e:errs.append(f'invalid JSON {name}: {e}')
plan=json.loads((root/'TEST_PLAN.json').read_text());cases=plan['cases']
if plan['count']!=len(cases):errs.append('test plan count mismatch')
if len(set(c['id'] for c in cases))!=len(cases):errs.append('duplicate test case ID')
if any(c['status']!='PROPOSED_NOT_EXECUTED' for c in cases):errs.append('proposal falsely marked executed')
print(f'R1 packet: {checked} hashed files, {len(cases)} proposed tests; {len(errs)} issues')
for e in errs:print('ERROR:',e)
sys.exit(0 if not errs else 1)
