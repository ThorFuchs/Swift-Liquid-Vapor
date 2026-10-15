#!/usr/bin/env python3
"""Check local bootstrap content and manifest. Does NOT verify Vapor compatibility."""
from pathlib import Path
import hashlib, json, sys, re
ROOT=Path(__file__).resolve().parents[1]
problems=[]
manifest_path=ROOT/'MANIFEST.sha256'
lock=json.loads((ROOT/'Documentation/References/UPSTREAM_LOCK.json').read_text(encoding='utf8'))
pkg=(ROOT/'Package.swift').read_text(encoding='utf8')
for sha in (lock['swift_liquid']['commit'],lock['vapor']['commit']):
    if sha not in pkg: problems.append('pinned source revision not found in Package.swift: '+sha)
for t in ['.product(name: "Liquid", package: "Swift-Liquid")','.product(name: "Vapor", package: "vapor")']:
    if t not in pkg: problems.append('required product missing: '+t)
for t in ['.package(url: "https://github.com/vapor/leaf', 'OpenAPIKit','FoundationModels','.target(name: "Liquid",']:
    if t in pkg: problems.append('forbidden or core-duplicate manifest declaration: '+t)
for p in (ROOT/'Sources/LiquidVapor').glob('*.swift'):
    content=p.read_text(encoding='utf8')
    executable_lines="\n".join(line for line in content.splitlines() if not line.lstrip().startswith("//"))
    for banned in ('import Leaf', 'import OpenAPIKit', 'JSONSerialization', 'AnyCodable', 'try! ', 'try? '):
        if banned in executable_lines: problems.append('forbidden source token '+banned+' in '+p.name)
    if not content.startswith('// SPDX-License-Identifier: Apache-2.0'):
        problems.append('missing source SPDX '+p.name)
expected=[]
for p in sorted(ROOT.rglob('*')):
    if not p.is_file() or p==manifest_path or '.build' in p.parts: continue
    if p.name.startswith('.DS_Store'): continue
    expected.append((p.relative_to(ROOT).as_posix(), hashlib.sha256(p.read_bytes()).hexdigest()))
if manifest_path.exists():
    found={}
    for line in manifest_path.read_text(encoding='utf8').splitlines():
        if line.strip():
            try: h,path=line.split('  ',1)
            except ValueError:
                problems.append('invalid manifest line: '+line)
                continue
            found[path]=h
    for path,h in expected:
        if path not in found: problems.append('missing manifest file: '+path)
        elif found[path]!=h: problems.append('checksum mismatch: '+path)
    for path in found:
        if not any(x[0]==path for x in expected): problems.append('stale manifest file: '+path)
else:
    problems.append('MANIFEST.sha256 missing (run packet builder)')
print(f'Swift-Liquid-Vapor bootstrap audit: {len(expected)} files checked, {len(problems)} issue(s)')
for p in problems:print('ERROR:',p)
sys.exit(0 if not problems else 1)
