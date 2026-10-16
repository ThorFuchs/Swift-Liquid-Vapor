#!/usr/bin/env python3
"""Validate final native receipts and write a decision-ready R2 evidence index."""
from pathlib import Path
import hashlib
import base64
import json
import re
import shlex
import subprocess

ROOT = Path(__file__).resolve().parents[1]
EV = ROOT / 'Evidence/R2-2026-10-16'
DOC = ROOT / 'Documentation/Qualification/R2'
BASE = 'f4e6578204ea327df48263dac6c1f309cbbe7f75'

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

if not __debug__:
    raise SystemExit('Run evidence verification with Python assertions enabled')
prior = json.loads((ROOT / 'Evidence/R1-2026-10-16/FINAL_NATIVE_VERIFICATION.json').read_text())
root_snapshot = {n: sha(ROOT / n) for n in prior['source_snapshot']}
assert root_snapshot == prior['source_snapshot']
assert sha(ROOT / 'Package.resolved') == '96607a33c9927fbc73932604c86343a667dd5c5aabb6783778f93566cc39394e'
host = ROOT / 'Development/R2-HostPolicy'
host_files = [host / 'Package.swift'] + sorted((host / 'Sources').rglob('*.swift')) + sorted((host / 'Tests').rglob('*.swift'))
host_snapshot = {str(p.relative_to(host)): sha(p) for p in sorted(host_files)}
without_origin = lambda lock: {k: v for k, v in lock.items() if k != 'originHash'}
assert without_origin(json.loads((host / 'Package.resolved').read_text())) == without_origin(json.loads((ROOT / 'Package.resolved').read_text()))
lanes = {}
labels = {'host-debug-qualified': (5, host_snapshot), 'host-release-qualified': (5, host_snapshot),
          'host-address-final': (5, host_snapshot), 'root-debug-final': (62, root_snapshot),
          'root-release-accepted': (62, root_snapshot), 'root-address-final': (62, root_snapshot)}
for label, (count, snapshot) in labels.items():
    receipt = json.loads((EV / label / 'command.json').read_text())
    log = EV / label / 'resolve.log'
    assert sha(log) == receipt['log_sha256']
    assert receipt['exit_code'] == 0 and not receipt['timed_out'] and not receipt['resource_stop'], label
    assert receipt['source_before'] == receipt['source_after'] == snapshot, label
    assert receipt['lock_before'] == receipt['lock_after'], label
    if 'address' in label:
        assert '--sanitize' in receipt['argv'] and 'address' in receipt['argv']
        assert not re.search(r'ERROR: (?:AddressSanitizer|LeakSanitizer)|SUMMARY: AddressSanitizer', log.read_text())
    summary = re.search(r'Test run with (\d+) tests in (\d+) suites passed[^\n]*', log.read_text())
    assert summary and int(summary[1]) == count, label
    receipt['test_summary'] = summary[0]
    lanes[label] = receipt

policy = json.loads((DOC / 'SUPPORTED_TOOLCHAIN.json').read_text())
role_suffixes = dict(swift='/usr/bin/swift', package_manager='/usr/bin/swift-package',
                     compiler_driver='/usr/bin/swiftc', manifest_library='/ManifestAPI/libPackageDescription.dylib',
                     plugin_library='/PluginAPI/libPackagePlugin.dylib')
for label in labels:
    attestation = json.loads((EV / label / 'attestation.json').read_text())
    for key in ['architecture', 'xcode', 'sdk_version', 'sdk_settings_sha256']:
        assert attestation[key] == policy[key], (label, key)
    for role, suffix in role_suffixes.items():
        actual = next(h for name, h in attestation['binary_sha256'].items() if name.endswith(suffix))
        assert actual == policy['binary_sha256'][role], (label, role)

responses = []
events = []
for label in ['host-debug-qualified', 'host-release-qualified', 'host-address-final']:
    lines = (EV / label / 'resolve.log').read_text().splitlines()
    assert not any('sensitive-' in line or 'private-' in line for line in lines), 'Raw host log sink disclosure: ' + label
    rows = [json.loads(l.removeprefix('R2_HTTP ')) for l in lines if l.startswith('R2_HTTP ')]
    assert len(rows) == 78, label
    assert {r['environment'] for r in rows} == {'development', 'testing', 'production'}
    assert all(r['sentinel_absent'] == 'true' for r in rows)
    for r in rows:
        body = base64.b64decode(r['body_base64'], validate=True)
        payload = json.loads(body)
        assert set(payload) == {'error', 'code', 'request_id'}
        assert payload['error'] is True
        expected = ('{"error":true,"code":"' + payload['code'] + '","request_id":"' + payload['request_id'] + '"}').encode()
        assert body == expected, 'Extra/escaped/unclassified body bytes in captured HTTP response'
        assert re.fullmatch(r'[A-F0-9]{8}(?:-[A-F0-9]{4}){3}-[A-F0-9]{12}', payload['request_id'])
        r['lane'] = label
        r['body_sha256'] = hashlib.sha256(body).hexdigest()
    responses.extend(rows)
    arrays = [json.loads(l.removeprefix('R2_EVENTS ')) for l in lines if l.startswith('R2_EVENTS ')]
    assert len(arrays) == 3 and all(len(a) == 26 for a in arrays)
    for a in arrays:
        assert all(set(e) == {'category', 'status', 'requestID'} for e in a)
    events.append({'lane': label, 'events': arrays})
    for prefix in ['R2_CANCELLATION confirmed_suspension=true typed_cancellation=true status=503',
                   'R2_CONCURRENCY TCP overlap=17 successes=16 safe_failure=1 exact_bytes=true',
                   'R2_PUBLIC_CONSUMER TCP lifecycle and exact HTML bytes PASS']:
        assert any(l.startswith(prefix) for l in lines), (label, prefix)

all_commands = []
for p in sorted(EV.glob('*/command.json')):
    r = json.loads(p.read_text())
    all_commands.append({'label': p.parent.name, 'argv': r['argv'], 'exit_code': r['exit_code'],
                         'elapsed_seconds': r['elapsed_seconds'], 'timed_out': r['timed_out'],
                         'resource_stop': r['resource_stop'], 'log_sha256': r['log_sha256']})
result = dict(root_source_snapshot=root_snapshot, root_snapshot_sha256=prior['snapshot_sha256'],
              host_source_snapshot=host_snapshot,
              host_snapshot_sha256=hashlib.sha256(json.dumps(host_snapshot, sort_keys=True).encode()).hexdigest(),
              root_lock_sha256=sha(ROOT / 'Package.resolved'), host_lock_sha256=sha(host / 'Package.resolved'),
              frozen_pins_equal=True, lanes=lanes, all_native_commands=all_commands,
              remote_ci='BLOCKED_NO_REMOTE', macos_26_2='NOT_EXECUTED',
              tsan={'status': 'BLOCKED', 'tests_executed': 0, 'basis': 'Unchanged R1 full failure + one-pin control; not rerun in R2'},
              public_release='HOLD')
(EV / 'FINAL_NATIVE_VERIFICATION.json').write_text(json.dumps(result, indent=2) + '\n')
(EV / 'HTTP_POLICY_RESPONSES.json').write_text(json.dumps(responses, indent=2) + '\n')
(EV / 'HTTP_POLICY_EVENTS.json').write_text(json.dumps(events, indent=2) + '\n')

test = '# R2 native qualification — 16 October 2026\n\n'
test += '| Lane | Exit | Tests | Wall seconds |\n|---|---:|---|---:|\n'
for name, r in lanes.items():
    test += f"| {name} | {r['exit_code']} | {r['test_summary']} | {r['elapsed_seconds']} |\n"
test += '''\nAll root lanes use the same unchanged 21-file R1 source/test/fixture input map,
snapshot `86d0aeae1e7db66c4650bd313e6c492a273814e8cbea77e4a0528200f4520b55`.
All three final host lanes use the same six-file host input map. Each source map
and generated lock is recorded before/after the command and rechecked by this
summary. Native tests include compilation under strict concurrency and
warnings-as-errors. Actual ASan object/runtime receipts are separate.

Host matrix: 26 responses × three application environments × three native lanes
= **234 recorded failure responses**. These are vectors, not 234 test functions.
Post-run decoding also validates every captured response's exact closed JSON
bytes and three-key schema, excluding additional/escaped private body fields.
Full host stdout/stderr is additionally checked for both synthetic-secret
prefixes, including attempted raw ambient logger messages and metadata.
Each lane additionally runs 17 overlapping TCP operations, suspended typed
cancellation and the two successful raw/escaped greeting routes. Original root
62 tests, including 17-operation isolation, remain unchanged and pass.

Warm, task-private R1 profiles were deliberately reused. This is fresh local R2
execution, not a cold resolver or external CI witness. Root graph was not resolved
again. The new host package generated its own lock normally; its 31 complete
identity/location/revision/version pin records exactly match root. Its originHash
differs because the root manifest differs.

TSan: **BLOCKED, tests 0**, carried forward from verified unchanged R1 evidence
and one-pin controls. No pointless rerun, waiver, suppression or pin/toolchain
change. macOS 26.2: **NOT_EXECUTED**, actual host 27.0 arm64/selected SDK 27.2.
External CI: **BLOCKED**, no configured remote/run ID. No race-free, stable Vapor
or minimum-runtime support is inferred.

Failure history: three host test-build attempts failed before tests (missing
Logging import; missing HTTPTypes import; String concatenation instead of URI
interpolation). The repaired native source and exact pre-repair bytes are
SHA-verified in HOST_PRIOR_SOURCE_SNAPSHOTS.zip. The earlier five-test Debug pass
precedes the added framework auth.require 401 witness; final lanes above include
it. The initial local YAML expression parser SyntaxError was repaired without
relaxing the workflow. Negative toolchain controls intentionally exit 2 before
SwiftPM spawn. All native failure logs/launch waits remain retained. One initial
negative-control attempt hit the owned-operation lock and its captured stderr
was not persisted before the harness assertion; that limitation is recorded and
the later completed conflict control is retained. Immutable R1 ZIP
retains its earlier failures, disk stops, resolver stalls and metadata caveats.
The first Release host run stopped at the enforced 1 GiB disk reserve (exit 125,
before tests). Completed task-owned old caches were hashed and reclaimed; the
separate accepted Release receipt is retained without overwriting the stop.
The first root Release run also stopped at the disk reserve before tests; the
accepted retry uses two compiler jobs. Runtime test/request concurrency is
unchanged. Earlier successful host Debug/Release source snapshots are retained
before final review narrowed unsupported 405 to the unclassified-error policy;
final host lanes all use that same reviewed source.
'''
(DOC / 'TEST_REPORT.md').write_text(test)
commands = '# Commands and toolchain\n\nAll local native commands and terminal results:\n\n'
for r in all_commands:
    commands += f"## {r['label']}\n\n```sh\n{shlex.join(r['argv'])}\n```\n\nExit {r['exit_code']}; {r['elapsed_seconds']} seconds; log SHA-256 `{r['log_sha256']}`.\n\n"
att = json.loads((EV / 'host-debug-qualified/attestation.json').read_text())
commands += '## Native tool selection\n\n```json\n' + json.dumps({k: att[k] for k in ['swiftpm_version', 'compiler_version', 'xcode', 'sdk_version', 'sdk_settings_sha256', 'os', 'architecture', 'environment', 'binary_sha256']}, indent=2) + '\n```\n\n'
commands += 'No global Xcode selection, SDK validation bypass or upstream source edit. Host-at-launch gaps and later overlap are recorded per lane; no claim of exclusive host control. Full TSan command/control provenance resides in immutable prior R1 archive and sanitized report draft.\n'
(DOC / 'COMMANDS_AND_TOOLCHAIN.md').write_text(commands)

fixtures = json.loads((ROOT / 'Development/R2-Briefing/Fixtures/R2_QUALIFICATION_CASES.json').read_text())
outcomes = {
    'R2-001': ('PASS', 'G0_SOURCE_AND_HISTORY.json; 21 root inputs and frozen lock unchanged'),
    'R2-002': ('PASS', 'G0_BASELINE.json + G0_SOURCE_AND_HISTORY.json; original ZIP/bundle/history verified'),
    'R2-003': ('PARTIAL', 'CI_TRUST_MODEL.json: reviewed workflow rejects PRs locally; service-side modified-workflow restrictions unexecuted'),
    'R2-004': ('PARTIAL', 'Local strict toolchain/native passes and protected-main predicate; external runner absent'),
    'R2-005': ('PASS', 'TOOLCHAIN_NEGATIVE_PREFLIGHT.json; missing/unknown selection exits 2 before SwiftPM spawn'),
    'R2-006': ('BLOCKED', 'CI_RUN_REPORT.json: no remote, runner, run ID or remote checkout witness'),
    'R2-007': ('PARTIAL', 'Immutable action SHAs/read-only token/no persisted checkout credentials; external runner/credential isolation prerequisites pending'),
    'R2-008': ('PASS', '234 real TCP matrix responses + typed external events across D/R/ASan'),
    'R2-009': ('PASS', 'Abort500/401/403/404 discard reason/header/body in all final lanes'),
    'R2-010': ('PASS', 'Random Authorization/Cookie sentinel guards and absence assertions over TCP'),
    'R2-011': ('PASS', 'Actual principal/session/User-Agent verified present then excluded; scoped no-op raw logger + typed sink'),
    'R2-012': ('PASS', 'Framework auth.require 401, actual router 404, expected Abort and returned 401/403/404 + safe fixed challenge'),
    'R2-013': ('PASS', 'Parse/strict/missing/encoding failure vectors, zero View/partial output'),
    'R2-014': ('PASS', 'Source/output/model quotas; overflow/NaN/Date/Data/Decimal failure vectors'),
    'R2-015': ('PASS', 'Confirmed actor continuation suspension, typed CancellationError at render boundary; safe host 503 in all final host lanes'),
    'R2-016': ('PASS', '17 overlapping TCP operations in host lanes + original unchanged root isolation regressions'),
    'R2-017': ('PASS', 'Exact raw/explicit escape Unicode output bytes remain unchanged'),
    'R2-018': ('PASS', 'Unchanged R1NamingTests rerun in all final root lanes; aliases remain demonstrated'),
    'R2-019': ('PASS', 'K/Kelvin counterexample remains; no ASCII-only strictness claim'),
    'R2-020': ('PASS', 'ExactNameExample + native exactRootAllowlistDoesNotAuthorizeAliases; root-only scope'),
    'R2-021': ('PARTIAL', 'Nested alias demonstrated, upstream B RFC decision-ready; owner choice/implementation unapproved'),
    'R2-022': ('PASS', 'Original exact-before-suffix and collision tests unchanged and rerun; no normalization added'),
    'R2-023': ('PASS', 'Fresh full 62 root tests + 5 host tests under ASan; actual instrumentation receipts'),
    'R2-024': ('BLOCKED', 'Unchanged R1 full TSan compile failure + one-pin control; tests 0'),
    'R2-025': ('PASS', 'Sanitized TSAN_ISSUE_DRAFT.md and original-log/reconstruction provenance; not submitted'),
    'R2-026': ('NOT_EXECUTED', 'PLATFORM_AVAILABILITY.json: actual host 27.0; no configured 26.2 endpoint'),
    'R2-027': ('PASS', 'Independent host package normal generated lock, public API/TCP lifecycle; original R1 2-test consumer preserved'),
    'R2-028': ('PARTIAL', '31-checkout/55-file legal ledger and original license texts; owner approval pending'),
    'R2-029': ('PARTIAL', 'Decision-ready dossier with beta-dependent/runtime/name/TSan limitations; publication approval pending'),
    'R2-030': ('PASS', 'All gates classified; final archive builder independently verifies manifest/CRC/bundle; no remote/release actions'),
}
for case in fixtures['cases']:
    status, evidence = outcomes[case['id']]
    case.update(status=status, evidence=evidence)
fixtures['purpose'] = 'R2 observed vectors and remaining decisions; counts are scenarios, not native test totals'
fixtures['owner_decision_status'] = 'PENDING'
(DOC / 'R2_CASE_RESULTS.json').write_text(json.dumps(fixtures, indent=2) + '\n')
(DOC / 'STATUS.md').write_text('''# Swift-Liquid-Vapor R2 — 16 October 2026

**R2 PARTIAL; PUBLIC RELEASE HOLD.** Local CI hardening and host policy engineering
are complete. External infrastructure and owner release decisions remain open.
Final commit/tree, patch, source maps and lock hashes are in the return's
SOURCE_BASELINE.json; original R1 branch/checkpoint is preserved.

| Gate | Status | Evidence / remaining action |
|---|---|---|
| R2-G0 | PASS | Exact R1 commit/ZIP/bundle, 21 root inputs, 31-pin lock; separate R2 branch; shipping source/API unchanged |
| R2-G1 | BLOCKED externally; local hardening PASS | No PR trigger; protected-main/opt-in predicate, pinned read-only checkout; 90 local combinations. No remote/runner/run ID; service-side restrictions unverified |
| R2-G2 | PASS local example/tests | Explicit host policy; 234 D/R/ASan TCP failure responses; 401/403/404, typed suspended cancellation and 17 overlapping operations. Host production adoption PENDING |
| R2-G3 | BLOCKED decision; RFC ready | Recommend B for stable, A only owner-approved trusted beta; exact-byte root guidance proven, nested dictionary identity unsupported |
| R2-G4 | PARTIAL | Fresh root 62/62 and host 5/5 ASan. TSan compile BLOCKED/tests 0 with sanitized report. macOS 26.2 NOT_EXECUTED |
| R2-G5 | PARTIAL, decision-ready | Public API/consumer audit; 31-package/55-file notice ledger; copyright/Apache/contribution/distribution approval PENDING |
| R2-G6 | PASS return engineering | Full tracked source, new diff/bundle, generated locks, all new raw failures/receipts, original R1 ZIP and complete manifest; final ZIP verification separate |

Final native root Debug/Release/ASan each pass 62/62 tests (12 suites); the separate
host example passes 5/5 tests (2 suites) per lane, including three environment
arguments. These are separate suites, not an inflated single 67-test root claim.
All runtime evidence here is macOS 27.0 arm64 with reviewed Swift 6.4/Xcode 27.2
selection. No cold/external runner or 26.2 runtime is fabricated. R1's earlier
consumer 2/2 is preserved; new host consumer/TCP execution is independently tied
to its generated 31-pin lock and final six-file source map.

The adapter renderer, context encoder, template bundle, Package.swift and accepted
root lock did not change. Raw Liquid HTML remains raw by default. No loader/cache,
Codable product, request injection, upstream edit or graph upgrade was introduced.
The example's scoped no-op ambient logger and typed exporter are intentional
host policy; no library middleware/global logging default is installed.

The failed first Release run stopped at the 1 GiB reserve before tests, followed
by task-owned hash-preserving cleanup and a distinct accepted receipt. Three
initial example compile errors and a local YAML-parser error were repaired;
all native failure logs and exact pre-repair source hashes/bytes remain inspectable.
Prior R1 stalls/failures remain in the byte-exact original archive.

Next move: owner chooses the naming release path, reviews the host HTTP/logging
contract and attribution/notice sheet, and separately authorizes/provisions trusted
external CI. Then obtain a genuine 26.2 host and approve either the unsubmitted
TSan report or a separately qualified toolchain/graph evaluation. No exception is
silently waived. Until then: **HOLD**, no initial public publication.

No remote creation, push, merge, PR, tag, release, license change or GitHub settings
mutation was authorized or performed. No upstream repository source was edited.
''')
print('PASS: final native/source/lock verification, 234 HTTP rows, case/command/test dossiers')
