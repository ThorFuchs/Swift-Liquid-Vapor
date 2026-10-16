#!/usr/bin/env python3
"""Audit actual frozen checkouts and license provenance; not a legal opinion."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument('--scratch', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
lock = json.loads((root / 'Package.resolved').read_text())
workspace = json.loads((args.scratch / 'workspace-state.json').read_text())
dependencies = {d['packageRef']['identity']: d for d in workspace['object']['dependencies']}
rows = []
for pin in lock['pins']:
    checkout = args.scratch / 'checkouts' / dependencies[pin['identity']]['subpath']
    head = subprocess.check_output(['git', '-C', str(checkout), 'rev-parse', 'HEAD'], text=True).strip()
    assert head == pin['state']['revision']
    for extra in [[], ['--cached']]:
        subprocess.run(['git', '-C', str(checkout), 'diff', *extra, '--exit-code'], check=True, capture_output=True)
    licenses = {}
    for p in checkout.iterdir():
        if p.is_file() and p.name.upper().startswith(('LICENSE', 'NOTICE', 'COPYING')):
            licenses[p.name] = {'sha256': hashlib.sha256(p.read_bytes()).hexdigest(),
                               'first_lines': p.read_text(errors='replace').splitlines()[:8]}
    rows.append({'identity': pin['identity'], 'location': pin['location'], 'state': pin['state'],
                 'actual_head': head, 'tracked_diff': 'clean', 'licenses': licenses,
                 'manifest_sha256': hashlib.sha256((checkout / 'Package.swift').read_bytes()).hexdigest()})
assert len(rows) == 31
args.output.write_text(json.dumps({'pin_count': len(rows), 'originHash': lock['originHash'], 'checkouts': rows}, indent=2) + '\n')
print('PASS: 31 actual checkout HEADs, clean tracked source, license/notice inventory')
