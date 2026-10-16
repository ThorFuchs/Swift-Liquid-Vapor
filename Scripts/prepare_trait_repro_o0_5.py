#!/usr/bin/env python3
"""Prepare original tiny local-Git resolver fixtures; not substitute Vapor modules.

Investigates the named/default trait pattern described in SwiftPM issue 10478.
Preparation alone establishes no diagnosis and executes no SwiftPM command.
"""
from pathlib import Path
import json
import os
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '.build/O0_5-2026-10-16/trait-repro'
OUT.mkdir(parents=True, exist_ok=True)
ENV = os.environ.copy()
ENV.update(GIT_AUTHOR_DATE='2026-10-16T00:00:00+0000', GIT_COMMITTER_DATE='2026-10-16T00:00:00+0000')
records=[]

def repository(name, dependencies='', targets='', traits=''):
    path=OUT/'repos'/name
    if path.exists(): raise SystemExit('Use a fresh repro path; refusing to overwrite '+str(path))
    (path/'Sources'/name).mkdir(parents=True)
    (path/'Sources'/name/(name+'.swift')).write_text('public struct '+name+'Marker: Sendable { public init() {} }\n')
    manifest=f'''// swift-tools-version: 6.4
import PackageDescription
let package = Package(name: "{name}", products: [.library(name: "{name}", targets: ["{name}"])],
    {traits}
    dependencies: [{dependencies}],
    targets: [.target(name: "{name}", dependencies: [{targets}])], swiftLanguageModes: [.v6])
'''
    (path/'Package.swift').write_text(manifest)
    commands=[['git','init','-b','main'],['git','add','.'],['git','-c','user.name=O0.5 Resolver Fixture','-c','user.email=fixture@example.invalid','commit','-m','Original minimal trait fixture'],['git','tag','1.0.0']]
    for command in commands:
        result=subprocess.run(command,cwd=path,env=ENV,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        records.append({'cwd':str(path),'argv':command,'exit_code':result.returncode,'output':result.stdout})
        result.check_returncode()
    return path

leaf=repository('TraitLeaf',traits='traits: [.trait(name: "Base"), .trait(name: "Extra"), .default(enabledTraits: ["Base"])],')
parents={}
for name,trait in [('ExtraParent',', traits: ["Extra"]'),('DefaultParent',''),('ExplicitBaseParent',', traits: ["Base"]')]:
    dep=f'.package(url: "{leaf.as_uri()}", exact: "1.0.0"{trait})'
    parents[name]=repository(name,dep,'.product(name: "TraitLeaf", package: "TraitLeaf")')
for case,chosen in [('mixed-default',['ExtraParent','DefaultParent']),('explicit-equivalent',['ExtraParent','ExplicitBaseParent']),('single-edge',['ExtraParent'])]:
    path=OUT/case
    (path/'Sources/Probe').mkdir(parents=True)
    deps=',\n'.join(f'.package(url: "{parents[name].as_uri()}", exact: "1.0.0")' for name in chosen)
    targets=', '.join(f'.product(name: "{name}", package: "{name}")' for name in chosen)
    (path/'Package.swift').write_text(f'''// swift-tools-version: 6.4
import PackageDescription
let package = Package(name: "TraitRepro", dependencies: [{deps}], targets: [.target(name: "Probe", dependencies: [{targets}])], swiftLanguageModes: [.v6])
''')
    (path/'Sources/Probe/Probe.swift').write_text('public struct ProbeMarker {}\n')
(OUT/'preparation.json').write_text(json.dumps({'purpose':'resolver-only original synthetic fixtures, not a Vapor compiler witness','commands':records},indent=2)+'\n')
print('Prepared '+str(OUT))
