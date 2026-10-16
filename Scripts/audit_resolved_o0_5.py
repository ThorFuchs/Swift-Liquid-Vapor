#!/usr/bin/env python3
"""Verify actual materialized revisions against the resolver-generated root lock."""
from pathlib import Path
import hashlib
import json
import subprocess

ROOT=Path(__file__).resolve().parents[1]
SCRATCH=ROOT/'.build/O0_5-2026-10-16/full-native-release-pm/scratch'
lock=json.loads((ROOT/'Package.resolved').read_text())
state=json.loads((SCRATCH/'workspace-state.json').read_text())
dependencies={d['packageRef']['identity']:d for d in state['object']['dependencies']}
rows=[]
for pin in lock['pins']:
    dependency=dependencies[pin['identity']]
    path=SCRATCH/'checkouts'/dependency['subpath']
    head=subprocess.check_output(['git','-C',str(path),'rev-parse','HEAD'],text=True).strip()
    assert head==pin['state']['revision'],pin['identity']
    for argv in [['git','-C',str(path),'diff','--exit-code'],['git','-C',str(path),'diff','--cached','--exit-code']]:
        subprocess.run(argv,check=True,capture_output=True)
    licenses={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in path.iterdir()
              if p.is_file() and p.name.upper().startswith(('LICENSE','NOTICE','COPYING'))}
    rows.append({'identity':pin['identity'],'location':pin['location'],'state':pin['state'],
                 'checkout':str(path),'actual_head':head,'tracked_source_diff':'clean',
                 'manifest_sha256':hashlib.sha256((path/'Package.swift').read_bytes()).hexdigest(),
                 'license_notice_hashes':licenses})
actual={r['identity']:r['actual_head'] for r in rows}
assert actual['swift-liquid']=='fb81cf4ff01f1bf098ceb5fff65638b1271294e0'
assert actual['vapor']=='88754c79b3bb298e2ff2765b092691aae8c757b1'
out=ROOT/'Evidence/O0_5-2026-10-16/resolved-checkout-audit.json'
out.write_text(json.dumps({'qualification':'Actual root graph checkout identity audit, not an HTTP test',
                          'package_resolved_sha256':hashlib.sha256((ROOT/'Package.resolved').read_bytes()).hexdigest(),
                          'pin_count':len(rows),'checkouts':rows},indent=2)+'\n')
print('PASS: '+str(len(rows))+' materialized root revisions match Package.resolved; tracked sources clean')
