#!/usr/bin/env python3
"""Original resolver fixtures for direct/default and conditional trait edges.

These contain marker targets only. They cannot witness any Vapor protocol.
No fetched third-party repository is modified or included in these fixtures.
"""
from pathlib import Path
import json
import os
import subprocess

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'.build/O0_5-2026-10-16/trait-edges'
if OUT.exists():raise SystemExit('Refusing to overwrite existing fixture')
OUT.mkdir(parents=True)
env=os.environ.copy()
env.update(GIT_AUTHOR_DATE='2026-10-16T00:00:00+0000',GIT_COMMITTER_DATE='2026-10-16T00:00:00+0000')
records=[]

def package(path,name,traits='',deps='',targetdeps=''):
    (path/'Sources'/name).mkdir(parents=True)
    (path/'Sources'/name/'Marker.swift').write_text('public struct '+name+'Marker: Sendable {}\n')
    (path/'Package.swift').write_text(f'''// swift-tools-version: 6.4
import PackageDescription
let package = Package(name: "{name}", products: [.library(name: "{name}", targets: ["{name}"])],
    {traits}
    dependencies: [{deps}],
    targets: [.target(name: "{name}", dependencies: [{targetdeps}])], swiftLanguageModes: [.v6])
''')

def version(path):
    for argv in [['git','init','-b','main'],['git','add','.'],['git','-c','user.name=O0.5 Resolver Fixture','-c','user.email=fixture@example.invalid','commit','-m','Original conditional trait fixture'],['git','tag','1.0.0']]:
        r=subprocess.run(argv,cwd=path,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        records.append({'argv':argv,'cwd':str(path),'exit_code':r.returncode,'output':r.stdout});r.check_returncode()

leaf=OUT/'repos/EmptyDefaultLeaf'
package(leaf,'EmptyDefaultLeaf','traits: [.trait(name: "Extra"), .default(enabledTraits: [])],')
version(leaf)
parent=OUT/'repos/ConditionalParent'
package(parent,'ConditionalParent','traits: [.trait(name: "Enable"), .default(enabledTraits: [])],',
        f'.package(url: "{leaf.as_uri()}", from: "1.0.0", traits: [.trait(name: "Extra", condition: .when(traits: ["Enable"]))])',
        '.product(name: "EmptyDefaultLeaf", package: "EmptyDefaultLeaf")')
version(parent)
for case,leaftraits,parenttraits in [
    ('conditional-default','',', traits: ["Enable"]'),
    ('conditional-explicit',', traits: ["Extra"]',', traits: ["Enable"]'),
    ('conditional-off','',', traits: []')]:
    package(OUT/case,'EdgeProbe',deps=f'.package(url: "{leaf.as_uri()}", from: "1.0.0"{leaftraits}), .package(url: "{parent.as_uri()}", from: "1.0.0"{parenttraits})',
            targetdeps='.product(name: "EmptyDefaultLeaf", package: "EmptyDefaultLeaf"), .product(name: "ConditionalParent", package: "ConditionalParent")')
(OUT/'preparation.json').write_text(json.dumps({'purpose':'resolver-only original synthetic fixtures','commands':records},indent=2)+'\n')
print('Prepared '+str(OUT))
