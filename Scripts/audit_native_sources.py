#!/usr/bin/env python3
"""Record real checkout identity/API/license evidence without copying upstream source."""
import hashlib
import argparse
import json
from pathlib import Path
import re
import subprocess

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--evidence', type=Path, default=root / 'Evidence/Native-2026-10-16')
args = parser.parse_args()
evidence = args.evidence.resolve()
evidence.mkdir(parents=True, exist_ok=True)
checks = {
    'Swift-Liquid': {
        'revision': 'fb81cf4ff01f1bf098ceb5fff65638b1271294e0', 'tag': '1.3.1',
        'files': {'Sources/Liquid/LiquidEngine.swift': ['context: LiquidObject', 'templates: [String: LiquidTemplate]', 'recovering: false'],
                  'Sources/Liquid/LiquidValue.swift': ['case integer(Int)', 'case object(LiquidObject)']}
    },
    'vapor': {
        'revision': '88754c79b3bb298e2ff2765b092691aae8c757b1', 'tag': '5.0.0-beta.4',
        'files': {'Sources/Vapor/View/ViewRenderer.swift': ['-> any ViewRenderer', 'async throws -> View'],
                  'Sources/Vapor/View/View.swift': ['public var data: Data', 'HTTPMediaType.html'],
                  'Sources/Vapor/Application.swift': ['public struct ServiceConfiguration: Sendable', 'case .provided(let renderer):'],
                  'Sources/VaporTesting/withApp.swift': ['services: Application.ServiceConfiguration', 'public func withApp<T>']}
    }
}
report = {'qualification': 'Source inspection only; not a native Vapor protocol witness', 'upstreams': {}}
for name, expected in checks.items():
    checkout = root / '.build/checkouts' / name
    revision = subprocess.check_output(['git', '-C', str(checkout), 'rev-parse', 'HEAD'], text=True).strip()
    tag_revision = subprocess.check_output(['git', '-C', str(checkout), 'rev-parse', expected['tag'] + '^{commit}'], text=True).strip()
    assert revision == tag_revision == expected['revision']
    subprocess.run(['git', '-C', str(checkout), 'diff', '--exit-code'], check=True)
    files = {}
    for relative, tokens in expected['files'].items():
        content = (checkout / relative).read_bytes()
        assert all(token in content.decode() for token in tokens), relative
        files[relative] = {'sha256': hashlib.sha256(content).hexdigest(), 'confirmed_tokens': tokens}
    licenses = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in checkout.glob('*') if p.is_file() and p.name.upper().startswith(('LICENSE', 'NOTICE'))}
    report['upstreams'][name] = dict(revision=revision, tag=expected['tag'], tracked_source_diff='clean', files=files, licenses=licenses)
urls = re.findall(r'\.package\(url:\s*"([^"]+)"', (root / 'Package.swift').read_text())
assert urls == ['https://github.com/ThorFuchs/Swift-Liquid.git', 'https://github.com/vapor/vapor.git']
report['direct_dependency_urls'] = urls
report['adapter_implicit_io_audit'] = 'No filesystem, network, loader or cache APIs in Sources/LiquidVapor; custom host code remains trusted'
for source in (root / 'Sources/LiquidVapor').glob('*.swift'):
    text = source.read_text()
    for banned in ['FileManager', 'URLSession', 'FileHandle', 'String(contentsOf:', 'Data(contentsOf:', 'import NIO', 'JSONSerialization', 'AnyCodable']:
        # Ignore explanatory comments for the serialization ban.
        assert banned not in '\n'.join(line for line in text.splitlines() if not line.lstrip().startswith('//')), (source, banned)
(evidence / 'source-api-review.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
