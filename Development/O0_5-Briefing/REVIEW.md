# Control-Tower Review: Swift-Liquid-Vapor O0/O1 First Return

**Date:** 2026-10-16  
**Primary archive:** `Swift-Liquid-Vapor-O0O1-2026-10-16.zip`  
**Review status:** core accepted provisionally; full integration blocked. No endorsement of release/publication.

## 1. Verified provenance and completeness

The reviewer independently read and safely extracted the submitted ZIP and verified:

- ZIP CRC: **PASS**.
- `PACKET_MANIFEST.sha256`: **243/243 listed files match**.
- `source/MANIFEST.sha256`: **62/62 listed source files match**.
- `source.git.bundle`: Git bundle verification **PASS**, complete two-commit history; `main` base `f89ad38c90c2bdd715d174c30dd41ef3b21a04c2` and work branch `c594cd30527bb725a31662144df5efcf0e4aaea5`.
- Checked-out bundle source matched the supplied `Package.swift`, `LiquidVaporRenderer.swift`, and `LiquidVaporContextEncoder.swift` hashes. Git patch/stat were inspectable.
- Return contains full source, build/resolve attempts, native isolated core logs, ASan/TSan histories, source audit, test matrix and issue register. Earlier failed runs were retained, including the recursion crash and initial toolchain mismatch.

The files are evidence of **reported execution on macOS**, not executions performed by the control tower. Tests below were validated by examining terminal log summaries, process exit codes, and `final-core-verification.json`.

## 2. Frozen baselines

| Component | Pinned revision | State |
|---|---|---|
| Adapter branch | `c594cd30527bb725a31662144df5efcf0e4aaea5` | Working source in return |
| Bootstrap base | `f89ad38c90c2bdd715d174c30dd41ef3b21a04c2` | Parent commit |
| Swift-Liquid | `fb81cf4ff01f1bf098ceb5fff65638b1271294e0` (1.3.1) | Real Liquid source used in core tests |
| Vapor | `88754c79b3bb298e2ff2765b092691aae8c757b1` (5.0.0-beta.4) | API examined; full package not compiled |
| Host toolchain | Xcode 27.2 beta, Swift 6.4; arm64 macOS 27.0 | Native core executed |
| Package floor | macOS 26.2 | Not exercised on a 26.2 host |
| `Package.resolved` | 31 materialized candidate transitive pins | **NOT validated** by completed SwiftPM resolution |

The two upstream tracked checkouts were clean in the returned source-audit. The SwiftPM package uses one `LiquidVapor` library target, direct dependencies `Liquid` and `Vapor`, and `VaporTesting` only in tests. `Development/SignatureProbe` is separate and was **not** the basis of the native core result. No upstream edits, remote push, merge, tag or publication were claimed.

## 3. Test and execution evidence

| Lane | Recorded command result | Meaning |
|---|---|---|
| Native real-Liquid core Debug | exit 0; **39 tests, 5 suites** | PASS, only encoder, template bundle and core Liquid composition |
| Native real-Liquid core Release, strict concurrency/warnings-as-errors | exit 0; **39 tests, 5 suites** | PASS, same exclusion of Vapor |
| Native real-Liquid core AddressSanitizer | exit 0; **39 tests, 5 suites** | PASS after source correction; earlier crash remains in evidence |
| Native real-Liquid core ThreadSanitizer | exit 0; **39 tests, 5 suites** | PASS after rerun; earlier disk exhaustion remains in evidence |
| Full SwiftPM Debug build | timeout exit 124 (240-second limit) | No native Vapor compilation certificate |
| Full SwiftPM Release build | timeout exit 124 (60-second limit) | No native Vapor compilation certificate |
| Full package Debug/Release tests | timeout exit 124 (each 60-second limit) | No executed renderer or route tests |
| Native HTTP/VaporTesting | not completed | Unqualified |
| Static source/license audit | exit 0 | One product, direct dependencies, no copied upstream shipping sources |

**Do not add results from the four 39-test runs to claim 156 distinct tests**. They are the same 39 test cases exercised in four configurations.

The first `swift package resolve` was run with mismatched Command Line Tools/SDK and restricted SwiftPM cache access and failed at manifest compilation. Subsequent attempts selected Xcode 27.2 and cleared `SDKROOT`, materialized numerous dependency checkouts, and then made no successful full-package completion inside recorded bounds. One sample captured an active SwiftPM process but does not establish its blocked function or underlying cause.

**No identified root cause** for the later graph-processing stalls. Do not claim this proves an unsatisfiable graph, malformed Vapor API, SwiftPM deadlock, or SwiftPM regression without a minimal reproducer and independently reviewed evidence. Build/test invocations were sometimes overlapping, making serial isolation especially important in the next wave.

## 4. Architectural correctness in the implementation

The code reveals the following positive, source-grounded properties:

1. `LiquidVaporRenderer` conforms textually to Vapor 5's `ViewRenderer` structure, uses a `Sendable` value with an immutable Liquid engine, and returns `self` from `for(_:)` without capturing the request. **Actual protocol conformance remains uncompiled.**
2. `render` obtains a compiled root by name, checked-encodes a keyed model, calls the actual throwing `LiquidEngine.render`, checks cancellation, converts completed UTF-8 output to `View(data:)` and checks cancellation again. It does not enable Liquid's diagnostic-recovery renderer or implicit HTML escaping.
3. `LiquidVaporContextEncoder` retains invocation-local boxes, reports terminal conversion failures, uses exact UTF-8 byte keys, rejects unsupported Date/Data/Decimal by default, and refuses nonfinite/overflowing numbers rather than silently coercing through a JSON or Double representation.
4. `LiquidVaporTemplates` holds immutable parsed `LiquidTemplate` values; it restricts names, rejects duplicate/ambiguous declarations, controls source/name capacities and performs no I/O.
5. Native tests exercise nested keyed/unkeyed containers, class inheritance, scalar-distinct context keys, optional absent/null, cancellation, quotas, filters, partials and a rendezvous of 16 concurrent renders.
6. No unreviewed network, filesystem loader, shadow template engine, vendor UI, generic reflection or Vapor 4 API was introduced.

## 5. Blocking findings and remaining risks

### B0 — Full Vapor graph/build has never completed

This is the release/blocking gate. Native Liquid success is real and valuable, but `ViewRenderer`, application startup, `withApp`, HTML HTTP response, request isolation and errors are only source-reviewed / unexecuted tests. First next wave: isolate resolver and build **sequentially**, then run the real test suites.

### P1 — Canonically equivalent partial names can alias

At `Sources/LiquidVapor/LiquidVaporTemplates.swift:26,80,84–88`, `compiled` is `[String: LiquidTemplate]` and lookups use ordinary Swift `String` dictionary equality. The constructor rejects colliding *declarations*, but a requested differently-normalized spelling may still resolve to another template. Pinned Swift-Liquid's downstream partial loader uses the same key semantics. The core suite reproduces this limitation; one cannot assert scalar-exact end-to-end partial identities. An upstream registry API or explicit restricted naming policy requires review; do **not** modify Swift-Liquid from the adapter worktree.

### P1 — Independent quotas and unmetered overlapping retention

The encoder's `maxNodes`, `maxDepth`, and `maxUTF8Bytes` are finite local budgets, and Liquid runtime budgets are separately finite. Their counters cannot simply be added into a trustworthy single invocation report. Retained input model allocations, encoded boxes, exact-key indexes, completed LiquidObject, partial bundle, Liquid runtime representations, output String and `View.data` may overlap. A measured peak RSS and comprehensive work ledger are not provided. **Do not claim fully compositional resource accounting, memory caps or arbitrary host-code sandboxing.**

### P1 — Conversion breadth is intentionally limited

`Encodable` implements an application-code callback; native synchronous/async host work is trusted. Integers are accepted only in the `Int` domain (with checked Int128/UInt128 downcast); finite floating point uses `Double`, without claiming exact decimal semantics. Date/Data/Decimal require explicit application conversion. Caller-created Swift dictionaries may have already merged canonically equivalent keys before the encoder sees them. Missing keyed properties and explicitly encoded null values are distinct in tested cases.

### P1 — Escaping is intentionally Liquid's, not Leaf's

A raw `{{ value }}` remains raw output. Tests confirm `| escape` is explicit, including arrays and custom-filter results. No contextual-HTML auto-escape or XSS-safety claim may attach to this adapter without a distinct API and semantic qualification. HTML responses do not automatically make content safe.

### P2 — Support matrix and beta lifecycle

Only macOS 27 arm64 native core was run. The declared macOS 26.2 floor, Linux, remote CI, beta/stable upgrade, and complete transitive licensing/release audit remain open. Future `LiquidCodable`, source loader/cache, request context projection and editor linting have design notes only, not authorized implementation.

## 6. Gate disposition

| Gate | Decision |
|---|---|
| O0 source/package law | **Pass on inspected source** |
| O0 compiler/toolchain selection | **Pass for real-Liquid core**; full graph blocked |
| O0 native full Vapor build | **Blocked** |
| O1 checked encoder, template bundle and real Liquid behavior | **Provisionally accept executed subset** |
| O1 Vapor ViewRenderer, HTTP, 16 concurrent requests, response security | **Blocked** |
| O1 total cumulative accounting / peak RSS | **Unqualified** (not represented as pass) |
| Production release/tag/publish | **Not authorized** |

**Next:** execute `CODEX_O0_5_KICKOFF.md` for one narrow graph-resolution + native Vapor test wave. Keep `c594cd3` as the working source baseline. Do not widen public features until the actual Vapor 5 integration is qualified.
