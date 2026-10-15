#!/usr/bin/env python3
"""Native partial lane against real pinned Liquid, never a Vapor conformance claim.

This disposable package excludes the Vapor renderer and tests only encoder and
template admission. It does not substitute modules or edit upstream checkouts.
"""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
liquid = root / '.build/checkouts/Swift-Liquid'
expected = 'fb81cf4ff01f1bf098ceb5fff65638b1271294e0'
actual = subprocess.check_output(['git', '-C', str(liquid), 'rev-parse', 'HEAD'], text=True).strip()
if actual != expected:
    raise SystemExit('Real Liquid checkout does not match the required pin')
subprocess.run(['git', '-C', str(liquid), 'diff', '--exit-code'], check=True)
package = root / '.build/core-qualification'
source = package / 'Sources/LiquidVapor'
tests = package / 'Tests/LiquidVaporTests'
source.mkdir(parents=True, exist_ok=True)
tests.mkdir(parents=True, exist_ok=True)
for name in ['LiquidVaporContextEncoder.swift', 'LiquidVaporTemplates.swift', 'LiquidVaporError.swift']:
    shutil.copy2(root / 'Sources/LiquidVapor' / name, source / name)
for name in ['ContextEncodingTests.swift', 'EncoderAdversarialTests.swift', 'TemplatesTests.swift', 'TemplateAdversarialTests.swift', 'CoreCompositionTests.swift']:
    shutil.copy2(root / 'Tests/LiquidVaporTests' / name, tests / name)
manifest = '''// swift-tools-version: 6.4
import PackageDescription
let package = Package(name: "LiquidVaporNativeCoreQualification", platforms: [.macOS("26.2")],
    dependencies: [.package(path: %s)], targets: [
        .target(name: "LiquidVapor", dependencies: [.product(name: "Liquid", package: "Swift-Liquid")]),
        .testTarget(name: "LiquidVaporTests", dependencies: ["LiquidVapor", .product(name: "Liquid", package: "Swift-Liquid")])
    ], swiftLanguageModes: [.v6])
''' % json.dumps(str(liquid))
(package / 'Package.swift').write_text(manifest)
command = ['swift', 'test', '--package-path', str(package), '--jobs', '4'] + sys.argv[1:]
print('PARTIAL native core lane; real Liquid at ' + actual, flush=True)
snapshot = {str(p.relative_to(package)): hashlib.sha256(p.read_bytes()).hexdigest()
            for folder in [source, tests] for p in sorted(folder.glob('*.swift'))}
print('SOURCE_SNAPSHOT ' + json.dumps(snapshot, sort_keys=True), flush=True)
print(json.dumps(command), flush=True)
sys.exit(subprocess.run(command, cwd=root).returncode)
