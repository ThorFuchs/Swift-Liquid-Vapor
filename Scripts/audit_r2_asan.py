#!/usr/bin/env python3
"""Verify actual native ASan object/runtime evidence, without executing binaries."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess

if not __debug__:
    raise SystemExit('Run instrumentation verification with Python assertions enabled')

p = argparse.ArgumentParser()
p.add_argument('scope', choices=['root', 'host'])
a = p.parse_args()
root = Path(__file__).resolve().parents[1]
profile = 'cold' if a.scope == 'root' else 'consumer'
out = root / '.build/R1-2026-10-16' / profile / 'scratch/out'
groups = {
    'adapter': list(out.rglob('LiquidVaporRenderer.o')),
    'engine': list(out.rglob('LiquidEngine.o')),
    'vapor': [p for p in out.rglob('Application.o') if '/vapor.build/' in str(p)],
    'executable': [p for p in out.rglob('*') if p.is_file() and '.xctest/Contents/MacOS/' in str(p)
                   and ('R2HostPolicy' in str(p) if a.scope == 'host' else 'Swift-Liquid-Vapor' in str(p))],
}
if a.scope == 'host':
    groups['host_policy'] = list(out.rglob('HostErrorPolicy.o'))
rows = []
for group, files in groups.items():
    # A profile can retain earlier plain artifacts. Select and hash actual ASan objects.
    found = []
    for path in files:
        symbols = subprocess.check_output(['nm', '-u', str(path)], text=True)
        markers = [line for line in symbols.splitlines() if '__asan' in line]
        if markers:
            row = dict(group=group, path=str(path), sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                       marker_symbols=markers)
            if group == 'executable':
                row['libraries'] = subprocess.check_output(['otool', '-L', str(path)], text=True)
            found.append(row)
    assert found, 'No actual ASan instrumentation for ' + group
    rows.extend(found)
receipt = dict(status='PASS', scope=a.scope, artifacts=rows,
               claim='Actual compiled adapter, engine, Vapor, test executable and host policy where applicable')
dest = root / 'Evidence/R2-2026-10-16' / (a.scope + '-asan-instrumentation.json')
assert not dest.exists()
dest.write_text(json.dumps(receipt, indent=2) + '\n')
print('PASS: actual ASan instrumentation in', len(rows), a.scope, 'artifacts')
