#!/usr/bin/env python3
"""Prepare an isolated exact-tag diagnostic; never changes shipping pins/upstreams."""
from pathlib import Path
import json
import shutil
import subprocess

root = Path(__file__).resolve().parents[1]
destination = root / '.build/tag-diagnostic'
destination.mkdir(parents=True, exist_ok=True)
manifest = (root / 'Package.swift').read_text()
lock = json.loads((root / 'Package.resolved').read_text())
for identity, checkout, tag, revision in [
    ('swift-liquid', 'Swift-Liquid', '1.3.1', 'fb81cf4ff01f1bf098ceb5fff65638b1271294e0'),
    ('vapor', 'vapor', '5.0.0-beta.4', '88754c79b3bb298e2ff2765b092691aae8c757b1')
]:
    actual = subprocess.check_output(['git', '-C', str(root / '.build/checkouts' / checkout), 'rev-parse', tag + '^{commit}'], text=True).strip()
    if actual != revision:
        raise SystemExit('Tag does not match pinned source revision')
    manifest = manifest.replace('revision: "' + revision + '"', 'exact: "' + tag + '"')
    for pin in lock['pins']:
        if pin['identity'] == identity:
            pin['state']['version'] = tag
for name in ['Sources', 'Tests']:
    shutil.copytree(root / name, destination / name, dirs_exist_ok=True)
(destination / 'Package.swift').write_text(manifest)
(destination / 'Package.resolved').write_text(json.dumps(lock, indent=2) + '\n')
print('Prepared exact-tag diagnostic at ' + str(destination))
