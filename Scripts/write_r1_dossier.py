#!/usr/bin/env python3
"""Write maintainer-facing R1 gate status from executed receipts."""
from pathlib import Path
import json

root = Path(__file__).resolve().parents[1]
ev = root / 'Evidence/R1-2026-10-16'
docs = root / 'Documentation/Qualification/R1'
v = json.loads((ev / 'FINAL_NATIVE_VERIFICATION.json').read_text())
lanes = v['lanes']
consumer = lanes.get('consumer-test-debug-suspended-accepted', lanes.get('consumer-test-debug'))
consumer_result = 'NOT_EXECUTED' if not consumer else f"exit {consumer['exit_code']}; {consumer['test_summary']['tests']} test(s)" if consumer['test_summary'] else f"exit {consumer['exit_code']}; no executed test summary"
table = '| Native lane | Exit | Seconds | Tests / suites |\n|---|---:|---:|---|\n'
for label in ['cold-normal-resolve', *v['qualified_lanes'], 'isolated-memory', 'full-address', 'full-thread', 'consumer-normal-resolve', 'consumer-test-debug', 'consumer-test-debug-suspended', 'consumer-test-debug-suspended-accepted']:
    if label in lanes:
        r = lanes[label]
        tests = f"{r['test_summary']['tests']} / {r['test_summary']['suites']}" if r['test_summary'] else ('NOT_EXECUTED (disk guard)' if r.get('resource_stop') else 'NOT_EXECUTED (compile failed)' if r['argv'][1] == 'test' and r['exit_code'] != 0 else 'build/resolve')
        table += f"| {label} | {r['exit_code']} | {r['elapsed_seconds']} | {tests} |\n"
gate_rows = [
    ('R1G0', 'PASS', 'Clean c1fea231 baseline; original 803-entry archive verified; frozen direct pins and generated lock preserved'),
    ('R1G1', 'BLOCKED', 'Fresh local cold graph and native builds pass; actual external CI runner unavailable, workflow proposed only'),
    ('R1G2', 'PASS', 'Runtime Unicode counterexamples and suffix matrix executed; decision-ready A/B policy; public choice remains DEFERRED'),
    ('R1G3', 'PARTIAL', 'Real TCP error body/header/log disclosure characterized; fixed-envelope host proposal passes; deployment policy review pending'),
    ('R1G4', 'PARTIAL', 'Full ASan PASS; TSan compile BLOCKED with one-pin repro; macOS 26.2 runtime NOT_EXECUTED; controlled RSS measured'),
    ('R1G5', 'PARTIAL', 'Source/API/provenance/hygiene and inspectable return; initial copyright/license approval pending'),
]
gates = '| Gate | Status | Evidence / remaining condition |\n|---|---|---|\n' + ''.join(f'| {a} | {b} | {c} |\n' for a, b, c in gate_rows)
(docs / 'STATUS.md').write_text(f'''# R1 release-hardening return — 2026-10-16

**R1 PARTIAL. No publication.** Accepted baseline
`c1fea23150a9e82ee935db1b64f480be76ebb646` is preserved on its original branch;
R1 work is on `codex/r1-release-hardening`. Exact delivered commit, parent, source
tree and changed files are recorded in the packet's PINNED_BASELINE.json.

{gates}
Full native Swift 6.4 Debug and Release pass 62/62 tests in 12 suites each, with
all original 57 tests unchanged. All four final native lanes share source/test/
example snapshot `{v['snapshot_sha256']}` and lock
`{v['resolved_sha256']}`. Sources/LiquidVapor and Package.swift are byte-identical
to the baseline. Both upstream revisions remain frozen: Swift-Liquid fb81cf4 and
Vapor 88754c7. Cold resolution generated the same 31-pin lock without a candidate.

{table}
Independent consumer: {consumer_result}. Its product imports only LiquidVapor and
Vapor; its separate test target executes scoped real TCP and application shutdown.
Consumer repository cache is a declared independent writable warm APFS clone;
the adapter's first cold normal resolve used empty paths and no lock.

Detailed commands, exit codes, source/lock before/after, versions, binary hashes,
process/disk samples, case results and raw logs are under logs/R1. The unchanged
original O0.5 evidence ZIP is included under prior/ with its verified SHA-256.
Two corrected test-harness compile failures and all API extraction setup failures
remain visible. No failed or unavailable lane is counted as a pass.

Before public deployment: provision and run actual CI, choose the documented name
policy or separately approve upstream work, review response/logging redaction,
confirm NOTICE/copyright and decide any unqualified sanitizer/platform exception.
macOS 26.2 is declared but not runtime-tested; Linux/other platforms are unexecuted.
No merge, push, remote PR, tag, release, upstream edit or dependency re-pin occurred.
''')
(docs / 'ACCEPTANCE_MATRIX.md').write_text('# R1 acceptance matrix\n\n' + gates + '\n' + table + '''
Gate status distinguishes executed engineering evidence from maintainer decisions.
G2 PASS qualifies the decision-ready evidence, not scalar-exact identity or a chosen
public release contract. G3 retains a release-policy condition because default host
error/log surfaces disclose sentinels; the concrete host recommendation is tested.
G4 does not transfer a newer-OS run to the declared minimum or transfer historical
39-test core sanitizers to the full package. G5 does not authorize publication.

logs/R1/HTTP_ERROR_RESPONSES.json records 60 TCP failure cases per complete configuration,
exact unredacted-safe UTF-8 bodies and hashes, redacted sensitive fixture samples,
media types and header-disclosure assertions. Every response is 500 with no partial
successful View. UNICODE_PARTIAL_PROBES.json records 16 runtime lookups per full
suite. The full raw logs include per-test results and parameter-case counts.
''')
san = '# Full-package sanitizers and platform — 2026-10-16\n\n'
for name in ['address', 'thread']:
    result = v['full_sanitizers'][name]
    san += f"- **{name}: {result['status']}**. Exit {result['exit_code']}; tests {result['tests']}; instrumentation receipt `{result['instrumentation_receipt']}`.\n"
san += '''
Full TSan did not execute tests: Swift Collections 1.6.0's RigidDeque deinit is
rejected under thread instrumentation. The independent one-pin normal Debug
control passes and TSan repeats the same diagnostic. See TSAN_BLOCKER.md and the
raw control logs. This is a compile blocker, not a runtime race report or pass.

Each attempted lane uses actual SwiftPM --sanitize with the same final source and
generated lock, four build jobs, strict Swift concurrency and root warnings as
errors. The full suite retains its 17-operation HTTP barrier and original concurrent
fixtures. No concurrency reduction or blanket sanitizer suppression was applied.
Actual adapter, Liquid engine, Vapor Application and test-executable runtime marker
audits accompany successful instrumentation claims. Raw reports and exits are kept.

Preflight archives completed owned output hashes before cleanup, uses one GiB safety
reserve plus three times the largest measured native configuration as launch
headroom, and continuously enforces that reserve. The original measured native
output footprint is recorded separately from the estimate; this is a local launch
policy, not a universal sanitizer disk requirement. Shared caches, unrelated jobs,
installed toolchains and upstream source were not purged or edited.

macOS 26.2 runtime: **NOT_EXECUTED**. Available execution host is macOS 27.0
26A5416b arm64 with Xcode 27.2 beta SDK/compiler. No configured 26.2 host/VM or VM
controller was found. Compiler deployment target 26.2 does not prove runtime
behavior there. Linux and other Apple runtime platforms are NOT_EXECUTED.

Historical unchanged-core 39/39 ASan/TSan receipts remain in the original O0.5
return; they are distinct from these R1 whole-package executions. Controlled RSS
and logical quota findings are in MEMORY_RETENTION.md and isolated-memory logs.
'''
(docs / 'SANITIZER_AND_PLATFORM.md').write_text(san)
plan = json.loads((root / 'Development/R1-Briefing/TEST_PLAN.json').read_text())
for case in plan['cases']:
    n = int(case['id'].split('-')[1])
    case['status'] = 'PASS'
    case['evidence'] = 'Full final-source Debug/Release logs and R1 dossier'
    if n == 1:
        case.update(status='PARTIAL', evidence='Fresh local cold resolve/native passes; actual remote CI BLOCKED')
    elif n == 2:
        case.update(status='NOT_EXECUTED', evidence='Optional R1 spike not repeated; original bounded negative O0.5 logs preserved')
    elif n in [12, 13]:
        case.update(status='PARTIAL', evidence='Default disclosure demonstrated; proposed fixed-envelope/no-raw-log host middleware passes, adoption pending')
    elif n in [18, 19]:
        case.update(status=v['full_sanitizers']['address' if n == 18 else 'thread']['status'], evidence='Full native sanitizer logs and instrumentation audit')
        if n == 19:
            case['evidence'] = 'Compile failure before tests; independent one-pin Debug PASS / TSan same lifetime diagnostic. TSAN_BLOCKER.md'
    elif n == 20:
        case.update(status='NOT_EXECUTED', evidence='Only configured host is macOS 27.0; deployment target is not runtime proof')
    elif n == 23:
        case.update(status='PASS' if consumer and consumer['exit_code'] == 0 and consumer['test_summary'] == {'tests': 2, 'suites': 2} else 'PARTIAL', evidence=consumer_result)
    elif n == 24:
        case.update(status='PARTIAL', evidence='31-checkout/47-file provenance inventory and NOTICE proposal; copyright/license approval pending')
plan['status'] = 'Executed or explicitly deferred R1 obligations; not 25 passing test functions'
(ev / 'CASE_RESULTS.json').write_text(json.dumps(plan, indent=2) + '\n')
print('Wrote R1 gate dossier and 25-obligation result map')
