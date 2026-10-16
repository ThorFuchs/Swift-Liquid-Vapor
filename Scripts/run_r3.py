#!/usr/bin/env python3
"""Wait for a host SwiftPM gap, then launch one bounded audited native operation.

No global settings or unrelated process signals. Existing warm R1 profiles are
deliberately reused; no cold-runner claim. Each command gets a new R3 receipt.
"""
from pathlib import Path
import argparse
import json
import os
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser()
p.add_argument('--label', required=True)
p.add_argument('--scope', choices=['root', 'host', 'consumer'], required=True)
p.add_argument('--idle-timeout', type=int, default=1800)
p.add_argument('command', nargs=argparse.REMAINDER)
a = p.parse_args()
assert a.command
ev = ROOT / 'Evidence/R3-2026-10-16'
wait = ev / (a.label + '-wait.json')
assert not wait.exists(), 'Do not overwrite receipts'
start = time.monotonic()
rows = []
while True:
    raw = subprocess.check_output(['ps', '-axo', 'pid,comm'], text=True)
    active = [line.strip() for line in raw.splitlines()
              if any(line.rstrip().endswith('/' + name) for name in ['swift-package', 'swift-build', 'swift-test'])]
    elapsed = round(time.monotonic() - start, 2)
    rows.append(dict(elapsed=elapsed, active=active))
    wait.write_text(json.dumps({'scope': 'host-at-launch', 'polls': rows}, indent=2) + '\n')
    if not active:
        break
    if elapsed > a.idle_timeout:
        print('NOT_EXECUTED: no host gap within bounded window', flush=True)
        sys.exit(125)
    print('WAIT: ' + a.label + ' for SwiftPM gap', flush=True)
    time.sleep(10)
env = os.environ.copy()
env.update(R1_XCODE_DEVELOPER_DIR='/Applications/Xcode-beta.app/Contents/Developer',
           R1_SWIFT_TOOLCHAIN='/Users/thorfuchs/Library/Developer/Toolchains/swift-6.4.0-RELEASE.xctoolchain')
package = ROOT if a.scope == 'root' else ROOT / ('Development/R2-HostPolicy' if a.scope == 'host' else 'Development/R1-Consumer')
profile = ROOT / '.build/R1-2026-10-16' / ('cold' if a.scope == 'root' else 'consumer')
argv = [sys.executable, str(ROOT / 'Scripts/ci_r1.py'), '--package-path', str(package),
        '--profile', str(profile), '--logs', str(ev), '--label', a.label]
if a.scope != 'root':
    argv.append('--consumer-lock')
argv.extend(a.command)
print('LAUNCH ' + a.label, flush=True)
sys.exit(subprocess.run(argv, env=env).returncode)
