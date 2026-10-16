#!/usr/bin/env python3
"""Require actual sanitizer runtime/instrumentation, beyond requested CLI flags."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument('sanitizer', choices=['address', 'thread'])
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
out = root / '.build/R1-2026-10-16/cold/scratch/out'
needle = '__asan' if args.sanitizer == 'address' else '__tsan'
objects = list(out.rglob('LiquidVaporRenderer.o'))
engines = list(out.rglob('LiquidEngine.o'))
vapor = [p for p in out.rglob('Application.o') if '/vapor.build/' in str(p)]
# Bundle directory names end in .xctest; only its Contents/MacOS file is executable.
executables = [p for p in out.rglob('*') if p.is_file() and '.xctest/Contents/MacOS/' in str(p)]
assert objects and engines and vapor and executables
rows = []
for p in objects + engines + vapor + executables:
    symbols = subprocess.check_output(['nm', '-u', str(p)], text=True)
    markers = [s for s in symbols.splitlines() if needle in s]
    assert markers, 'No sanitizer instrumentation in ' + str(p)
    row = {'file': str(p), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest(), 'runtime_marker_symbols': markers}
    if p in executables:
        row['linked_libraries'] = subprocess.check_output(['otool', '-L', str(p)], text=True)
        load_commands = subprocess.check_output(['otool', '-l', str(p)], text=True)
        row['build_version_lines'] = [s.strip() for s in load_commands.splitlines() if any(t in s for t in ['LC_BUILD_VERSION', ' minos ', ' sdk ', ' platform '])]
    rows.append(row)
receipt = {'sanitizer': args.sanitizer, 'qualification': 'Actual adapter, Liquid engine, Vapor Application objects and complete test executable contain sanitizer runtime references', 'artifacts': rows}
(root / 'Evidence/R1-2026-10-16' / ('full-' + args.sanitizer + '-instrumentation.json')).write_text(json.dumps(receipt, indent=2) + '\n')
print('PASS actual', args.sanitizer, 'instrumentation in', len(rows), 'native artifacts')
