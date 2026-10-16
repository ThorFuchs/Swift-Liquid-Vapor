#!/usr/bin/env python3
"""Preflight a full native sanitizer lane, reclaiming only completed R1 outputs."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import subprocess

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('sanitizer', choices=['address', 'thread'])
args = parser.parse_args()
ev = root / 'Evidence/R1-2026-10-16'
profile = root / '.build/R1-2026-10-16/cold'
out = profile / 'scratch/out'
label = 'full-' + args.sanitizer
receipt_path = ev / (label + '-preflight.json')
assert not receipt_path.exists(), 'Do not overwrite a preflight receipt'
# Refuse cleanup while an owned operation is running. No other process is killed.
for live in ev.glob('*/live-process.json'):
    command = live.parent / 'command.json'
    if not command.exists():
        pid = json.loads(live.read_text())['pid']
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            continue
        raise SystemExit('Unfinished live operation: ' + live.parent.name)
files = [p for p in out.rglob('*') if p.is_file()]
rows = {str(p.relative_to(out)): {'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()} for p in files}
measured = ev / 'normal-build-storage.json'
if not measured.exists():
    assert args.sanitizer == 'address'
    sizes = {config: sum(r['bytes'] for n, r in rows.items() if config in Path(n).parts) for config in ['Debug', 'Release']}
    measured.write_text(json.dumps({'configuration_bytes': sizes, 'output_bytes': sum(r['bytes'] for r in rows.values())}, indent=2) + '\n')
sizes = json.loads(measured.read_text())['configuration_bytes']
reserve = 1024**3
# Conservative local estimate based on this graph's actual completed build sizes.
# This is a launch allowance, not a universal sanitizer-size theorem. The runner
# also stops the owned command if free space crosses the reserve while executing.
required = reserve + 3 * max(sizes.values())
before = shutil.disk_usage(root)._asdict()
(ev / (label + '-reclaimed-output-hashes.json')).write_text(json.dumps(rows, indent=2) + '\n')
if out.exists():
    shutil.rmtree(out)
after = shutil.disk_usage(root)._asdict()
receipt = {'sanitizer': args.sanitizer, 'disk_before': before, 'disk_after_completed_output_cleanup': after,
           'normal_configuration_bytes': sizes, 'required_free_bytes': required, 'safety_reserve_bytes': reserve,
           'estimate': 'reserve + three times largest measured native configuration; runtime reserve enforced',
           'sanitizer_options': {k: os.environ.get(k) for k in ['ASAN_OPTIONS', 'TSAN_OPTIONS']},
           'status': 'LAUNCH' if after['free'] >= required else 'NOT_EXECUTED_INSUFFICIENT_HEADROOM'}
receipt_path.write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps(receipt, indent=2), flush=True)
if after['free'] < required:
    raise SystemExit(125)
argv = ['python3', str(root / 'Scripts/ci_r1.py'), '--package-path', str(root / '.build/R1-2026-10-16/fresh-root'),
        '--profile', str(profile), '--logs', str(ev), '--label', label, '--timeout', '1800',
        'test', '--disable-automatic-resolution', '-c', 'debug', '--jobs', '4', '--sanitize', args.sanitizer,
        '-Xswiftc', '-strict-concurrency=complete', '-Xswiftc', '-warnings-as-errors']
raise SystemExit(subprocess.run(argv).returncode)
