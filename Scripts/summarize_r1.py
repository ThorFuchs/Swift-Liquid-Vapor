#!/usr/bin/env python3
"""Extract executed R1 receipts; never synthesize a pass from a missing lane."""
from pathlib import Path
import hashlib
import base64
import json
import re

root = Path(__file__).resolve().parents[1]
ev = root / 'Evidence/R1-2026-10-16'
lanes = {}
for p in sorted(ev.glob('*/command.json')):
    row = json.loads(p.read_text())
    if 'source_after' not in row:
        continue
    log = (p.parent / 'resolve.log').read_text(errors='replace')
    count = re.findall(r'Test run with (\d+) tests? in (\d+) suites? passed', log)
    row['test_summary'] = {'tests': int(count[-1][0]), 'suites': int(count[-1][1])} if count else None
    row['test_case_results'] = [s for s in log.splitlines() if re.search(r'Test .+ (?:passed|failed|skipped)', s)]
    row['skipped_lines'] = [s for s in log.splitlines() if 'skipped' in s.lower()]
    lanes[p.parent.name] = row
qualified = ['final-build-debug', 'fresh-test-debug-third', 'final-build-release', 'final-test-release']
snapshot = lanes['final-test-release']['source_after']
for name in qualified:
    row = lanes[name]
    assert row['exit_code'] == 0, name
    assert row['source_before'] == row['source_after'] == snapshot, name
    assert row['lock_before'] == row['lock_after'] == hashlib.sha256((root / 'Package.resolved').read_bytes()).hexdigest(), name
for name in ['fresh-test-debug-third', 'final-test-release']:
    assert lanes[name]['test_summary'] == {'tests': 62, 'suites': 12}
    assert not lanes[name]['skipped_lines']
for rel, digest in snapshot.items():
    assert hashlib.sha256((root / rel).read_bytes()).hexdigest() == digest, rel
summary = {'baseline': 'c1fea23150a9e82ee935db1b64f480be76ebb646', 'source_snapshot': snapshot,
           'snapshot_sha256': hashlib.sha256(json.dumps(snapshot, sort_keys=True).encode()).hexdigest(),
           'snapshot_hash_algorithm': 'SHA256 of Python json.dumps(source_snapshot, sort_keys=True), UTF-8',
           'resolved_sha256': hashlib.sha256((root / 'Package.resolved').read_bytes()).hexdigest(),
           'qualified_lanes': qualified, 'lanes': lanes,
           'source_unchanged': True, 'remote_CI': 'BLOCKED', 'macOS_26_2_runtime': 'NOT_EXECUTED'}
summary['full_sanitizers'] = {}
for sanitizer in ['address', 'thread']:
    label = 'full-' + sanitizer
    row = lanes.get(label)
    instrument = ev / (label + '-instrumentation.json')
    status = 'NOT_EXECUTED'
    if row:
        stable = row['source_before'] == row['source_after'] == snapshot and row['lock_before'] == row['lock_after'] == summary['resolved_sha256']
        passed = row['exit_code'] == 0 and row['test_summary'] == {'tests': 62, 'suites': 12} and stable and instrument.exists()
        status = 'PASS' if passed else 'BLOCKED'
    summary['full_sanitizers'][sanitizer] = {'status': status, 'lane': label,
        'exit_code': row['exit_code'] if row else None, 'tests': row['test_summary'] if row else None,
        'instrumentation_receipt': instrument.name if instrument.exists() else None}
(ev / 'FINAL_NATIVE_VERIFICATION.json').write_text(json.dumps(summary, indent=2) + '\n')
unicode, http, memory = [], [], []
for label in ['fresh-test-debug-third', 'final-test-release', 'full-address', 'full-thread', 'isolated-memory']:
    log = ev / label / 'resolve.log'
    if not log.exists():
        continue
    for line in log.read_text(errors='replace').splitlines():
        for prefix, target in [('R1_UNICODE ', unicode), ('R1_HTTP ', http), ('R1_MEMORY ', memory)]:
            if line.startswith(prefix):
                record = json.loads(line[len(prefix):])
                record['lane'] = label
                if prefix == 'R1_UNICODE ':
                    record['declared_scalars'] = [f'U+{ord(c):04X}' for c in record['declared']]
                    record['lookup_scalars'] = [f'U+{ord(c):04X}' for c in record['lookup']]
                    output = base64.b64decode(record['output_utf8'])
                    record['output_utf8_hex'] = output.hex()
                    record['output_sha256'] = hashlib.sha256(output).hexdigest()
                if prefix == 'R1_HTTP ':
                    body = record['redacted_body'].encode()
                    record['redacted_body_utf8_hex'] = body.hex()
                    record['redacted_body_sha256'] = hashlib.sha256(body).hexdigest()
                    record['bytes_are_original_response'] = record['body_leak'] == 'false'
                target.append(record)
(ev / 'UNICODE_PARTIAL_PROBES.json').write_text(json.dumps(unicode, ensure_ascii=True, indent=2) + '\n')
(ev / 'HTTP_ERROR_RESPONSES.json').write_text(json.dumps(http, ensure_ascii=True, indent=2) + '\n')
(ev / 'MEMORY_PROBES.json').write_text(json.dumps(memory, indent=2) + '\n')
supplement = lanes.get('consumer-test-debug-suspended-accepted')
if supplement:
    assert supplement['exit_code'] == 0 and supplement['test_summary'] == {'tests': 2, 'suites': 2}
    assert supplement['source_before'] == supplement['source_after']
    package = root / 'Development/R1-Consumer'
    for relative, digest in supplement['source_after'].items():
        assert hashlib.sha256((package / relative).read_bytes()).hexdigest() == digest
    log = (ev / 'consumer-test-debug-suspended-accepted/resolve.log').read_text()
    match = re.search(r'R1_SUSPENDED_CANCEL status=(\d+) content_type=(.*?) body_utf8=(\S+)', log)
    assert match
    body = base64.b64decode(match[3])
    (ev / 'SUSPENDED_CANCELLATION.json').write_text(json.dumps({
        'lane': 'consumer-test-debug-suspended-accepted', 'exit_code': 0,
        'consumer_tests': 2, 'consumer_suites': 2, 'status': int(match[1]), 'content_type': match[2],
        'response_body_utf8_hex': body.hex(), 'response_body_sha256': hashlib.sha256(body).hexdigest(),
        'fixture_assertions': ['actor-confirmed stored continuation / parkedCount == 1', 'child render cancelled before continuation released', 'handler observed CancellationError', 'no completed View, prefix/suffix or model sentinel'],
        'source_snapshot': supplement['source_after'], 'scope': 'Independent native Debug TCP supplement; root 62-test matrix unchanged'
    }, indent=2) + '\n')
print('Verified final-source Debug/Release 62/62; extracted', len(unicode), 'Unicode rows,', len(http), 'HTTP responses,', len(memory), 'memory rows')
