#!/usr/bin/env python3
"""One-pin independent compiler failure control; never modify upstream source."""
from pathlib import Path
import fcntl
import importlib.util
import json
import os
import subprocess

root = Path(__file__).resolve().parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ci = load('r1_ci', root / 'Scripts/ci_r1.py')
bounded = load('r1_bounded', root / 'Scripts/graph_matrix_o0_5.py')
package = root / 'Development/R1-Repro/collections-tsan'
profile = root / '.build/R1-2026-10-16/collections-tsan'
profile.mkdir()
logs = root / 'Evidence/R1-2026-10-16/collections-tsan-repro'
logs.mkdir()
with (root / '.build/r1-operation.lock').open('w') as guard:
    fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
    swift, env, attestation = ci.selection()
    paths = {key: profile / key for key in ['scratch', 'cache', 'configuration', 'security', 'module-cache']}
    subprocess.run(['cp', '-cR', str(root / '.build/R1-2026-10-16/cold/cache'), str(paths['cache'])], check=True)
    for p in paths.values():
        p.mkdir(exist_ok=True)
    attestation['cache_provenance'] = 'Independent writable APFS clone of completed R1 resolver repository cache; no candidate root lock'
    (logs / 'attestation.json').write_text(json.dumps(attestation, indent=2) + '\n')
    env['CLANG_MODULE_CACHE_PATH'] = str(paths['module-cache'])
    env['SWIFTPM_MODULECACHE_OVERRIDE'] = str(paths['module-cache'])
    common = ['--package-path', str(package), '--scratch-path', str(paths['scratch']), '--cache-path', str(paths['cache']),
              '--config-path', str(paths['configuration']), '--security-path', str(paths['security']), '--manifest-cache', 'local']
    commands = [('resolve', ['package', *common, 'resolve']),
                ('debug', ['build', *common, '--disable-automatic-resolution', '-c', 'debug', '--jobs', '4']),
                ('thread', ['build', *common, '--disable-automatic-resolution', '-c', 'debug', '--jobs', '4', '--sanitize', 'thread'])]
    result = []
    for label, tail in commands:
        row = bounded.run([swift, *tail], package, env, logs / label, 300, minimum_free_bytes=1024**3)
        result.append({'label': label, **row})
        if label == 'resolve':
            assert row['exit_code'] == 0
            lock = json.loads((package / 'Package.resolved').read_text())
            assert len(lock['pins']) == 1 and lock['pins'][0]['state']['revision'] == 'a0cb0954ecb21e4e31b0070e6ed5674e8556685a'
        elif label == 'debug':
            assert row['exit_code'] == 0
    (logs / 'results.json').write_text(json.dumps(result, indent=2) + '\n')
    print('Controls:', [(r['label'], r['exit_code']) for r in result])
