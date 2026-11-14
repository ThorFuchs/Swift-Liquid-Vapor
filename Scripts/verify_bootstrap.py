#!/usr/bin/env python3
"""Check local bootstrap content and manifest. Does NOT verify Vapor compatibility."""
from pathlib import Path
import argparse, hashlib, json, os, sys, re
parser=argparse.ArgumentParser()
parser.add_argument('--write-manifest', action='store_true', help='Explicitly refresh source checksums before auditing')
args=parser.parse_args()
ROOT=Path(__file__).resolve().parents[1]
problems=[]
manifest_path=ROOT/'MANIFEST.sha256'
historical_lock=json.loads((ROOT/'Documentation/References/UPSTREAM_LOCK.json').read_text(encoding='utf8'))
active_lock_path=ROOT/'Documentation/References/ACTIVE_UPSTREAM_LOCK.json'
lock=json.loads(active_lock_path.read_text(encoding='utf8')) if active_lock_path.exists() else historical_lock
pkg=(ROOT/'Package.swift').read_text(encoding='utf8')
if len(re.findall(r'\.package\(url:', pkg)) != 2:
    problems.append('shipping manifest must have exactly two direct dependencies')
if len(re.findall(r'\.library\(', pkg)) != 1:
    problems.append('shipping manifest must export exactly one library product')
for key in ('swift_liquid','vapor'):
    source=lock[key]
    requirement=source.get('requirement', {'kind':'revision','value':source['commit']})
    kind=requirement['kind']
    label={'revision':'revision','exactVersion':'exact'}.get(kind)
    if not label:
        problems.append('unsupported manifest requirement: '+str(kind))
        continue
    pattern=(r'\.package\(\s*url:\s*"'+re.escape(source['repo'])+
             r'"\s*,\s*'+label+r':\s*"'+re.escape(requirement['value'])+r'"\s*\)')
    if not re.search(pattern,pkg):
        problems.append('active source requirement not found in Package.swift: '+source['identity'])
if active_lock_path.exists():
    package_hash=hashlib.sha256((ROOT/'Package.swift').read_bytes()).hexdigest()
    resolved_path=ROOT/'Package.resolved'
    resolved_bytes=resolved_path.read_bytes()
    resolved=json.loads(resolved_bytes)
    pins=resolved.get('pins',[])
    by_identity={pin['identity']:pin for pin in pins}
    if len(by_identity)!=len(pins): problems.append('duplicate package identities in Package.resolved')
    if len(pins)!=lock['pin_count']: problems.append('unexpected Package.resolved pin count')
    if package_hash!=lock['package_manifest_sha256']: problems.append('Package.swift hash differs from active source record')
    if hashlib.sha256(resolved_bytes).hexdigest()!=lock['package_resolved_sha256']:
        problems.append('Package.resolved hash differs from active source record')
    if resolved.get('originHash')!=package_hash: problems.append('Package.resolved origin hash differs from Package.swift')
    for key in ('swift_liquid','vapor'):
        source=lock[key]
        pin=by_identity.get(source['identity'])
        if not pin or pin.get('state',{}).get('revision')!=source['commit']:
            problems.append('active source revision differs from Package.resolved: '+source['identity'])
        elif pin.get('location')!=source['repo']:
            problems.append('active source URL differs from Package.resolved: '+source['identity'])
        requirement=source.get('requirement', {})
        if pin and requirement.get('kind')=='exactVersion' and pin.get('state',{}).get('version')!=requirement['value']:
            problems.append('active exact version differs from Package.resolved: '+source['identity'])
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
paths=[]
for directory, folders, filenames in os.walk(ROOT):
    folders[:]=[name for name in folders if name not in {'.git', '.build', '.swiftpm', 'Return', '__pycache__'}]
    paths.extend(Path(directory)/name for name in filenames)
for p in sorted(paths):
    if not p.is_file() or p==manifest_path: continue
    relative=p.relative_to(ROOT)
    if any(part in {'.git', '.build', '.swiftpm', 'Return', '__pycache__'} for part in relative.parts): continue
    if len(relative.parts)>1 and relative.parts[0]=='Evidence' and relative.parts[1].startswith(('Native-', 'O0_5-', 'R1-', 'R2-', 'R3-', 'R4-')): continue
    if p.suffix in {'.log', '.pyc'}: continue
    if p.name.startswith('.DS_Store'): continue
    expected.append((relative.as_posix(), hashlib.sha256(p.read_bytes()).hexdigest()))
if args.write_manifest:
    manifest_path.write_text(''.join(h+'  '+path+'\n' for path,h in expected),encoding='utf8')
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
