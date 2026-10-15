#!/usr/bin/env python3
"""Package committed source, truthful native evidence and the O0/O1 handoff."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess
import zipfile

root = Path(__file__).resolve().parents[1]
date = '2026-10-16'  # User's qualification date in Europe/Berlin.
name = 'Swift-Liquid-Vapor-O0O1-' + date
packet = root / 'Return' / name
evidence = root / 'Evidence' / ('Native-' + date)

def git(*args):
    return subprocess.check_output(['git', *args], cwd=root)

if git('status', '--porcelain').strip():
    raise SystemExit('Commit the reviewable source and evidence metadata before packaging')
commit = git('rev-parse', 'HEAD').decode().strip()
baseline = git('rev-list', '--max-parents=0', 'HEAD').decode().strip()
branch = git('branch', '--show-current').decode().strip()
packet.mkdir(parents=True, exist_ok=True)
(packet / 'source').mkdir(exist_ok=True)
(packet / 'logs').mkdir(exist_ok=True)
for relative in git('ls-files', '-z').decode().split('\0'):
    if not relative:
        continue
    destination = packet / 'source' / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(root / relative, destination)
for path in evidence.iterdir():
    if path.is_file():
        shutil.copy2(path, packet / 'logs' / path.name)
(packet / 'source.patch').write_bytes(git('diff', '--binary', baseline, commit))
subprocess.run(['git', 'bundle', 'create', str(packet / 'source.git.bundle'), '--all'], cwd=root, check=True)

records = []
for path in sorted(evidence.glob('*.json')):
    record = json.loads(path.read_text())
    if isinstance(record, dict) and 'command' in record:
        records.append((path.name, record))

def lane(label):
    path = evidence / (label + '.json')
    if not path.exists():
        return 'NOT EXECUTED / no completed record'
    record = json.loads(path.read_text())
    log = (evidence / (label + '.log')).read_text(errors='replace')
    counts = re.findall(r'Test run with (\d+) tests in (\d+) suites passed', log)
    suffix = ', ' + counts[-1][0] + ' tests / ' + counts[-1][1] + ' suites' if counts else ''
    if record.get('timed_out'):
        return 'TIMEOUT, exit 124, ' + str(record['timeout_seconds']) + ' seconds'
    return ('PASS' if record.get('exit_code') == 0 else 'FAILED/INCOMPLETE') + ', exit ' + str(record.get('exit_code')) + suffix

def write(filename, text):
    (packet / filename).write_text(text.strip() + '\n')

write('STATUS.md', f'''# O0/O1 return — {date}

**PARTIAL — release certification BLOCKED by incomplete full-package graph/build qualification.**

Source commit: `{commit}`. Seed: `{baseline}`. Branch: `{branch}`.
No remote, merge, package publication or release tag. Both direct upstream checkouts are unchanged.

| Lane | Observed result |
|---|---|
| Native core Debug | {lane('core-return-debug')} |
| Native core Release, strict concurrency and warnings as errors | {lane('core-return-release')} |
| Final core AddressSanitizer | {lane('core-address-qualified')} |
| Final core ThreadSanitizer | {lane('core-thread-qualified')} |
| Full package Debug | {lane('build-debug')} |
| Full package Release | {lane('build-release')} |
| Full package Debug tests | {lane('test-debug')} |
| Full package Release tests | {lane('test-release')} |

Core means the actual encoder, bundle and pinned Liquid composition. It excludes the renderer/Vapor witness and HTTP fixtures. It is not a signature shim. Full native ViewRenderer conformance, Application initialization and VaporTesting.withApp remain unqualified. The complete dependency lock is a candidate whose checkouts were materialized, not a successfully validated graph.

Implemented: terminal admission failures, direct mutable storage and exact-key indexing, checked integer conversion including Int128, active delegation/depth bounds, strict UTF-8 byte ingestion, finite name limits and final response cancellation checks. Tested: native core cases and executed lanes above. Deferred/blocked: Vapor responses, request isolation, unified metering, measured peak RSS, Linux, macOS 26.2 runtime floor, remote CI and publication.

Read GATE_RETURN.md, TEST_MATRIX_RESULTS.md and TOOLCHAIN_AND_COMMANDS.txt before interpreting readiness. Earlier failures and incomplete sanitizer attempts remain in logs; no success is inferred from an interrupted process.
''')
lock = json.loads((root / 'Package.resolved').read_text())
source_lock = {'date':date, 'timezone':'Europe/Berlin', 'source_commit':commit, 'seed_commit':baseline,
               'branch':branch, 'merge_status':'not merged; main retains seed', 'remotes':git('remote','-v').decode(),
               'working_tree':'clean at packaging', 'toolchain':'Apple Swift 6.4 (swiftlang-6.4.0.34.1)',
               'xcode':'27.2 / 27B5019j', 'sdk':'macOS 27.2', 'host':'macOS 27.0 / 26A5416b / arm64',
               'declared_minimum':'macOS 26.2; not runtime-tested at that minimum',
               'direct_lock':json.loads((root / 'Documentation/References/UPSTREAM_LOCK.json').read_text()),
               'package_resolved_status':'candidate, materialized, full graph validation did not finish',
               'package_resolved':lock}
write('SOURCE_AND_LOCK.json', json.dumps(source_lock, indent=2))
commands = ['Qualification date '+date+' Europe/Berlin; timestamps below are UTC.',
            'Initial directory had no .git. Executed git init -b main; git add .; git commit -m "chore: preserve supplied O0/O1 bootstrap seed"; git switch -c codex/o0-o1-native-qualification. Exit 0 after workspace .git sandbox denial was retried with approved access.',
            'Negative exit codes in early resolver JSON mean signal termination (SIGINT=-2; Python shell status 254). Timeout wrapper uses 124. Null means the disk-full recorder lost the terminal status.',
            'Candidate lock was constructed from fetched exact tag revisions plus versions selected in resolve-xcode.log; unresolved choices were latest fetched tags. It was not accepted as a certified graph.',
            'Disposable .build/tag-diagnostic was removed after its recorded timeout and the disk-full event. No upstream source was edited.', '']
for record in json.loads((evidence / 'baseline-commands.json').read_text()):
    commands.append(json.dumps(record))
for filename, record in sorted(records, key=lambda pair: pair[1].get('started_utc', '')):
    commands += [filename, record.get('shell_command', json.dumps(record['command'])),
                 'exit='+str(record.get('exit_code'))+'; timeout='+str(record.get('timed_out', False)),
                 'start='+str(record.get('started_utc'))+'; end='+str(record.get('ended_utc')),
                 'output=logs/'+record.get('log',''), '']
write('TOOLCHAIN_AND_COMMANDS.txt', '\n'.join(commands))
write('API_AND_DEPENDENCIES.md', '''# API and dependency findings

One shipping library product: LiquidVapor. Exactly two direct SwiftPM dependencies: Swift-Liquid (Liquid) and Vapor (Vapor plus test-only VaporTesting). See SOURCE_AND_LOCK.json for all 31 candidate pins. Only the direct commits/tags and the native dependency-free Liquid lane are verified. The upstream working trees have clean tracked-source diffs.

Pinned source review confirms ViewRenderer: Sendable, for(_:) -> any ViewRenderer and async throws render(_:_:). Application.ServiceConfiguration(viewRenderer: .provided(...)) is supplied at initialization. View stores Data and encodes an HTML response. withApp accepts services. See logs/source-api-review.json for file hashes. These are source observations; the native Vapor compiler witnesses and HTTP results are blocked.

LiquidEngine's parsed-template render overload, LiquidObject, exact scalar-key behavior, integer/number cases, local limits and error propagation were checked against the real 1.3.1 commit. Core tests use those real APIs. The adapter calls throwing render, never diagnostics recovery. No Vapor 4 registration/request-view APIs, implicit request projection, upstream source edits or alternate engine were introduced.

Public additions in this wave: Source(name, utf8: [UInt8]) throws; maxNameUTF8Bytes (default 1024) and corresponding typed errors. Encoding maxDepth now accepts 1...128 and also bounds active generic delegation. Int128/UInt128 require exact host Int representation. Date/Data/Decimal still require caller-written conversion. No decoding API, loader, cache or server is supplied.
''')
matrix = ['# Acceptance matrix observations', '', 'PASS CORE means only the isolated native real-Liquid lane. All Vapor-specific runtime claims remain blocked.', '', '| ID | Result | Evidence / limitation |', '|---|---|---|']
for line in (root / 'Documentation/Qualification/TEST_MATRIX.md').read_text().splitlines():
    match = re.match(r'\| ([ETVM]\d+) \|', line)
    if not match:
        continue
    identifier = match.group(1)
    if identifier.startswith('E'):
        result, detail = 'PASS CORE', 'ContextEncodingTests and EncoderAdversarialTests; final native core logs and source snapshots'
    elif identifier.startswith('T'):
        result, detail = 'PASS CORE', 'TemplatesTests, TemplateAdversarialTests, CoreCompositionTests'
        if identifier == 'T09':
            result, detail = 'OBSERVED LIMITATION', 'Canonical-equivalent root AND partial references alias through Swift String dictionary keys; upstream proposal required for scalar-exact names'
    elif identifier == 'V10':
        result, detail = 'SOURCE AUDIT ONLY', 'No adapter I/O APIs; host Encodable/filter code is trusted; no runtime syscall tracing claim'
    elif identifier.startswith('V'):
        result, detail = 'BLOCKED', 'Full Vapor graph processing did not complete; fixtures written, no native HTTP/protocol witness result'
    elif identifier == 'M01':
        result, detail = 'PARTIAL', 'Logical quotas tested; overlapping buffers documented; peak RSS and cumulative ledger unmeasured'
    elif identifier == 'M02':
        result, detail = 'DOCUMENTED', 'Arbitrary synchronous model/filter work is trusted host code and cannot be sandboxed by Encoder'
    elif identifier == 'M03':
        result, detail = 'PARTIAL', 'Core tested on macOS 27 arm64 / Swift 6.4; full package, Linux and macOS 26.2 runtime floor unqualified'
    else:
        result, detail = 'PARTIAL SOURCE AUDIT', 'Direct licenses and clean upstream source checked; full transitive legal/release audit deferred'
    matrix.append('| '+identifier+' | '+result+' | '+detail+' |')
write('TEST_MATRIX_RESULTS.md', '\n'.join(matrix))
write('CAPABILITY_MATRIX.md', '''# Capability matrix

| Capability | Implemented | Executed evidence | Qualified scope / deferred work |
|---|---|---|---|
| Checked keyed Encodable bridge | Yes | Native core suites | Local typed admission; host code remains trusted |
| Int/Int128 bounds, float finiteness, missing/null, exact model keys | Yes | Native adversarial vectors | Host Int range; no decimal arithmetic promise |
| Date/Data/Decimal strategies | Default rejection | Native rejection tests | Opt-in automatic strategies deferred |
| Immutable source bundle and strict UTF-8 bytes | Yes | Native source/partial tests | In-memory caller ingestion only |
| Scalar-exact template names end to end | No | Native root/partial canonical alias reproduction | Upstream dictionary API limitation |
| Parsed Liquid composition and 16 simultaneous contexts | Yes | Actual pinned Liquid engine + barrier filter | Core composition; HTTP remains blocked |
| Vapor 5 protocol and services adapter | Source implemented | Exact upstream source/API review | Native witness blocked |
| HTTP HTML bytes, status, headers, request-secret isolation | Fixtures written | Full package tests time out before compile | Runtime qualification blocked |
| Independent finite conversion/render quotas | Yes | Native inclusive boundaries and core errors | No unified ledger or peak RSS guarantee |
| Address/Thread sanitizers | Executed lanes | STATUS.md and original logs | Only final successful core lanes are qualified |
| macOS 27 arm64 / Swift 6.4 core | Yes | Native debug/release | Full package still blocked |
| macOS 26.2 runtime floor / Linux / remote CI | Declared or planned | No native runtime/remote lane | Deferred, no support claim |
| Loader/cache, request projection, LiquidCodable, LQ2 lint | Design notes only | O1.5 review | Implementation deferred |
''')
write('CONFORMANCE_TESTS.md', '''# Tests and safety decisions

Core lane compiles three actual adapter source files and five test files with the real pinned Liquid path dependency. run_core_qualification.py verifies the checkout SHA and clean source diff before copying this repository's own source/tests to a disposable package. No substitute Vapor/Liquid modules exist in the lane. Final logs include SHA-256 source snapshots.

Vectors cover keyed/unkeyed/single containers; nested and super encoders including actual class inheritance; absent optional versus explicit null; empty keyed versus unwritten values; duplicate exact UTF-8 keys; scalar-distinct Unicode names; signed/unsigned and Int128 bounds; finite Float/Double and negative zero; Foundation Date/Data/Decimal rejection; thrown and caught host failures; conflict/overwrite/incomplete trees; local quotas and same-path recursive delegation; cancellation before/during conversion; strict byte ingestion, syntax errors, nested suffix/aliases, source/count/name budgets; actual include/render scopes; raw and escaped collections/custom filters; missing/cyclic partials, strict filter failures, source/depth/loop/output/step/context errors; 16 renders held concurrently in a shared filter, with one failure and 15 disjoint successful contexts.

The first expanded quota fixture incorrectly expected limitExceeded from an oversized range. The pinned engine reports rendering("Range exceeds iteration limit") before cumulative loop charging. The fixture was corrected to iterate an input array, preserving the core's error semantics. The failed run is retained.

No model decoder is provided. No JSON roundtrip, reflection, AnyCodable, implicit decimal/Date/Data strategy or numeric Double fallback is used. Missing fields remain absent; explicit nil is null. Caller-created Swift dictionaries may already have coalesced canonically equivalent keys. Incomplete/failed model trees never become returned LiquidObject values in tested core cases.

RendererTests, SemanticQualificationTests and VaporIntegrationTests remain full-package fixtures with no successful native execution. The renderer's final Data allocation and cancellation checks are source-reviewed only. See STATUS.md and every original log for exact pass/fail and sanitizer scope.
''')
write('GATE_RETURN.md', '''# Gate return

O0.0 PARTIAL: correct native toolchain and exact direct tags/commits, candidate transitive graph only.
O0.1 BLOCKED: full debug/release builds timed out before compilation; isolated core builds do not satisfy this gate.
O0.2 PARTIAL: native encoder/template/core composition tests executed; renderer/Vapor fixtures blocked.
O0.3 BLOCKED: no native Application/withApp/HTTP result.
O0.4 SOURCE AUDIT PASS: one product, two direct dependencies, no vendored upstream implementation in shipping source.
O1.0 CORE TESTED: hostile boundary cases, terminal errors, depth/number/key policies. Trusted host code remains outside allocation/time guarantees.
O1.1 CORE TESTED WITH LIMITATION: Unicode canonical aliasing remains in the pinned partial dictionary API.
O1.2 PARTIAL: real engine fidelity tested; Vapor HTML transport remains blocked.
O1.3 PARTIAL: 16 real core renders synchronize inside one engine/filter with isolated context/error state; Vapor concurrent HTTP fixtures unqualified.
O1.4 PARTIAL: independent finite quotas tested; no cumulative ledger or peak RSS guarantee. Sanitizer results are individual lanes in STATUS.md.
O1.5 DOCUMENTED: see source/Documentation/Decisions/O1_5_DESIGN_REVIEW.md. Complete return artifact produced even though release gates remain partial.
''')
write('SEMANTIC_RISKS.md', '''# Remaining semantic risks and defects

1. Full Vapor native conformance and HTTP behavior remain unqualified because the graph operations did not finish in bounded attempts. No exact cause or unsatisfiable graph is claimed.
2. Swift-Liquid's [String: LiquidTemplate] loader aliases canonical-equivalent Unicode references. The bundle rejects colliding declarations, but cannot change the upstream map's lookup equality. This is reproduced in native core tests. Do not claim scalar-exact partial identity.
3. Conversion quotas and engine render quotas are independent. Box storage, exact-key byte indexes, final LiquidObject, runtime values, output String and View Data can overlap. No measured peak-RSS, CPU or cumulative accounting guarantee.
4. Encodable/filter implementations are trusted arbitrary application code. They may execute I/O, recurse directly or block without calling checkpoints. Adapter-driven generic delegation is bounded; that is not a general host-code sandbox.
5. Raw Liquid output is HTML, not implicitly escaped. Explicit escape filters remain necessary; HTML contexts beyond text need an application policy. Int bridging is exact only within Int bounds; arithmetic semantics belong to the pinned engine, with no decimal promise.
6. Date/Data/Decimal reject by default. String source ingestion cannot recover malformed bytes replaced earlier; the byte initializer rejects malformed UTF-8 explicitly.
7. Historical ASan recursion failure was reproduced and fixed by separating the scalar-cast frame from recursion; final ASan and TSan core suites pass on matching source snapshots. The initial TSan build hit disk exhaustion and lost its terminal JSON status. Original failures and the crash summary remain in the packet. No full Vapor sanitizer result is claimed.

Fixed adapter defects: sanitizer-sensitive scalar conversion frames separated from recursion, repeated copying/linear duplicate scans, swallowed admission failures, same-path generic recursion admission, unsupported wide integer mapping, unbounded template-name length and missing post-Data cancellation checkpoint. Renderer-specific fixes still await native Vapor compilation.
''')
write('SECURITY_AND_RESOURCE_NOTES.md', '''# Security and resource scope

Caller-provided immutable sources only. No implicit file/network/database reads, cache or loader APIs are present in adapter source. Names reject absolute paths, traversal components, empty segments, NUL and backslash; engine partial lookup is restricted to the supplied map. This is a source audit and native map behavior test, not OS sandbox/syscall qualification. Arbitrary caller model/filter code is trusted.

Local default encoder quotas: 100000 conservative visits, 64 depth and 8388608 key/string UTF-8 bytes. Depth configuration is 1...128 and also limits active generic delegation. Bundle: 512 names, 1024 UTF-8 bytes per name, and sum(sources)+largest root within sourceBytes. Parsed once; no automatic reload. Core render quotas are independent and retain native errors. Caller allocation before admission is outside these limits.

The final View Data copy adds retained output memory. No partial successful View is intentionally published: encoder/core failures throw and cancellation is checked before and after output copying. The latter transport claim is source-reviewed pending Vapor compilation. No benchmark, server, loader, cache, multitenant service, custom tag, SwiftUI or editor integration was started.
''')
write('UPSTREAM_API_PROPOSALS.md', '''# Focused proposals; no upstream changes made

## Graph-processing reproduction

Use source/Package.swift, source/Package.resolved (candidate), source/Documentation/References/UPSTREAM_LOCK.json and TOOLCHAIN_AND_COMMANDS.txt on Apple Swift 6.4 / Xcode 27.2. Run bounded swift package resolve and swift build --force-resolved-versions. Recorded attempts fetched/materialized 31 exact checkouts but did not return; the alternate native backend and exact-release-tag diagnostic also timed out. The initial one-second resolver sample is retained. Reduce to Vapor-only in a separate diagnostic session, compare a fresh SwiftPM cache and a qualified Swift 6.4 toolchain, then report a minimal reproducer with the graph, tool versions and bounded stack sample. No specific resolver bug or upstream API incompatibility has been proven.

## Scalar-exact partial registry

Current public templates dictionaries use Swift String equality. Propose a separately reviewed LiquidTemplateRegistry built from ordered entries and scalar-exact keys, with duplicate rejection, bounded source admission and the existing exact-then-.liquid fallback. Keep the dictionary overload for compatibility and document its equality behavior. Acceptance: composed/decomposed declarations and references stay distinct; true duplicates fail; suffix behavior, error taxonomy and source admission remain unchanged. Native core tests in this packet reproduce current aliasing; no upstream fix is claimed.

## Cumulative accounting and Codable ownership

Do not compose two finite counters into an end-to-end claim. A shared per-invocation ledger or prepaid typed context contract would require explicit ownership/visit/copy units, cancellation and overlap instrumentation across encoding and core rendering. It needs upstream review and qualification. See O1_5_DESIGN_REVIEW.md for the accounting contract and proposed dependency-free LiquidCodable product. Nothing is relocated in this wave.
''')
write('NOTICE_AUDIT.md', '''# Source and notice audit

The supplied scaffold retains its Apache-2.0 LICENSE/NOTICE, with maintainer approval still required before publication as documented by the seed. No upstream Liquid/Vapor implementation is copied into shipping Sources or the return source snapshot. SwiftPM checkouts and disposable diagnostic builds are excluded from the packet.

Actual direct upstream license/notice filenames and SHA-256 hashes are recorded in logs/source-api-review.json at the exact tag commits: Swift-Liquid Apache-2.0; Vapor MIT and its NOTICES.txt. The adapter contains original boundary code and test fixtures; historical signature modules are confined to Development/SignatureProbe and were not used for native qualification. Leaf remains research precedent only. Complete transitive release/legal auditing and package publication are deferred while graph validation remains incomplete.
''')
write('NEXT_WAVE.md', '''# Next focused wave

1. Reproduce and isolate full package graph processing in a clean, bounded Swift 6.4 lane, preserve the direct commits, validate or replace the candidate transitive lock deliberately. Do not upgrade Liquid/Vapor or edit upstream code silently.
2. Complete native full debug/release builds, all suites, strict concurrency, Application/withApp route bytes/content type, 16 concurrent HTTP requests, secret isolation and canceled/error route behavior. Compile the public example. O0 stays incomplete until these pass.
3. Resolve any outstanding sanitizer failure with source hashes and sufficient disk space. Add a resource-retention measurement lane only for the explicit logical/peak questions; leave significant performance work to EngineBench.
4. Review scalar-exact partial identities upstream and decide whether the documented dictionary alias limitation is acceptable for a prerelease. Keep encoding policies and raw Liquid escaping unchanged.
5. Review O1_5_DESIGN_REVIEW.md. Codable relocation, explicit context projection, source protocol/sandbox/cache, LQ2 lint and stable Vapor tagging are document-only proposals requiring their own focused authorization/qualification.

Linux, the macOS 26.2 runtime floor and remote self-hosted CI remain separate evidence gates. No merge, release tag or publication without maintainer authorization after successful gates.
''')
manifest = []
for path in sorted(packet.rglob('*')):
    if path.is_file() and path.name != 'PACKET_MANIFEST.sha256':
        manifest.append(hashlib.sha256(path.read_bytes()).hexdigest() + '  ' + path.relative_to(packet).as_posix())
write('PACKET_MANIFEST.sha256', '\n'.join(manifest))
archive = packet.with_suffix('.zip')
with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED) as output:
    for path in sorted(packet.rglob('*')):
        if path.is_file():
            output.write(path, name + '/' + path.relative_to(packet).as_posix())
with zipfile.ZipFile(archive) as output:
    assert output.testzip() is None
    for line in (packet / 'PACKET_MANIFEST.sha256').read_text().splitlines():
        digest, relative = line.split('  ', 1)
        assert hashlib.sha256(output.read(name + '/' + relative)).hexdigest() == digest
verification = dict(archive=str(archive), source_commit=commit, files=len(manifest),
                    sha256=hashlib.sha256(archive.read_bytes()).hexdigest(), zip_crc='PASS', packet_checksums='PASS')
archive.with_suffix('.verification.json').write_text(json.dumps(verification, indent=2) + '\n')
print(json.dumps(verification, indent=2))
