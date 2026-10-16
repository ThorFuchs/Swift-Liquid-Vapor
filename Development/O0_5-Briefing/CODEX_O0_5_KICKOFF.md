# Codex Kickoff — Swift-Liquid-Vapor O0.5 Graph & Native Vapor 5 Qualification

**Decision:** authorize **one focused engineering wave** to unblock SwiftPM graph processing and qualify the existing Vapor 5 adapter. Do not start O2 loader/cache, `LiquidCodable`, new tags, cross-platform expansion, or performance work during this wave.

**Input:** immutable `Swift-Liquid-Vapor-O0O1-2026-10-16.zip` return and current local checkout on `codex/o0-o1-native-qualification`. Read this document, then `REVIEW.md`, `SWIFTPM_DIAGNOSTICS.md`, `VAPOR_ACCEPTANCE.md` and `SEMANTIC_DEBT.md` before editing.

## Mission and acceptance

1. Reproduce why the full SwiftPM graph does not finish, with clean, bounded, **serialized** diagnostics isolating Vapor-only, Swift-Liquid-only and combined graphs.
2. Restore successful full package resolution **without changing upstream source code or the two direct pinned commits silently**.
3. Achieve native Swift 6.4 Debug/Release builds and tests for the entire `LiquidVapor` target, `VaporTesting` and end-to-end HTTP routes.
4. Preserve the 39/39 passing real-Liquid core baseline and strict Swift-JSON-free / OpenAPIKit-free / no-shadow-engine architecture.
5. Return reproducible evidence with any blocked qualification clearly visible.

### Frozen source identity

- Adapter return commit `c594cd30527bb725a31662144df5efcf0e4aaea5` (base `f89ad38c90c2bdd715d174c30dd41ef3b21a04c2`).
- Swift-Liquid release 1.3.1 `fb81cf4ff01f1bf098ceb5fff65638b1271294e0`.
- Vapor 5.0.0-beta.4 `88754c79b3bb298e2ff2765b092691aae8c757b1`.
- Host target Apple Swift 6.4, Xcode 27.2 beta, macOS 27 arm64; package declares macOS 26.2 minimum. The full graph has **not** passed.
- `Package.resolved` in the return is a **candidate** with 31 materialized version pins, not a completed graph verification. Do not rebrand it as a validated lock.

## G0 — Ground truth and controlled environment

1. Confirm checkout matches `c594cd3`, no uncommitted concurrent work, no remotes changed, both upstream tagged SHAs and manifests recorded. Record complete `git status`, `Package.swift`, `Package.resolved` SHA and upstream source revisions.
2. Pin one fully matched Xcode compiler + SDK: `DEVELOPER_DIR`, `SDKROOT`, `xcrun --find swift`, `xcrun --find swiftc`, `swift --version`, `xcrun --show-sdk-path`, `xcodebuild -version`, `sw_vers`. Correct initial CommandLineTools/SDK mismatch without suppressing checks or disabling sandbox by default.
3. Record user/workspace cache path access, scratch-path ownership, free disk, and whether any `swift package`, `swift build` or `swift test` process is already running. Serialize package-manager operations. Do not blanket-delete shared caches or rewrite the user's SwiftPM configuration.
4. Verify that the four qualified core receipts correspond to the same source snapshot (return `final-core-verification.json`). Do not run expensive sanitizer suites while graph diagnosis is active.

**Gate:** one reproducible, clean toolchain/environment snapshot. A deliberate denial or real environmental restriction is reported as such, not silently bypassed.

## G1 — Isolate the SwiftPM failure without changing product semantics

1. Prepare *three disposable root packages* using the provided `Scripts/graph_matrix.py`: (a) pinned Swift-Liquid only, (b) pinned Vapor only, (c) both pins. Use the real development-Mac toolchain; never modify upstream repos or the original adapter checkout with this probe.
2. Run resolve tests sequentially in dedicated scratch directories. Record start/end time, exact command, exit, complete stdout/stderr and latest activity. Bound each operation, but do not interpret a short timeout as proof of a broken graph. A new bound may be chosen and documented when the first result shows real progress.
3. Compare successful/failed nodes in the three cases. For an apparently stalled process, use a bounded CPU/thread sample, subprocess tree and SwiftPM debug logs to distinguish fetch, manifest compilation, dependency solver, lock contention and actual compilation. Preserve the process sample as diagnostic evidence, not a root-cause certificate.
4. Run the **original** manifest `swift package dump-package` and `swift package resolve` only after host/toolchain correctness is proven and no other SwiftPM job is running. Use the candidate lock only for a separately labeled force-resolved test. Reconcile any candidate pin/version conflicts against declared upstream requirements; do not manually manufacture a 'passing' `Package.resolved`.
5. If Vapor-only hangs too, produce the smallest Vapor-only reproduction with pinned revision, toolchain, manifest, resolver logs and process sample. Investigate known toolchain/resolver problems separately; do not assume an adapter bug.
6. If only combined hangs, identify the exact version/trait/identity conflict with evidence. A temporary trait experiment is allowed in a disposable repro; a production trait change must be separately shown to preserve all required `Vapor`/`VaporTesting` APIs and features.
7. Where a truly verified resolver/SwiftPM toolchain fix is found, apply the **minimal change**, rerun resolution and record the post-fix `Package.resolved` SHA and all resolved revisions. Do not unilaterally upgrade Swift-Liquid/Vapor or edit the upstream checkouts.

**Gate:** `swift package resolve` succeeds against the actual adapter manifest; complete graph is independently validated, and a clean exact-pinned build proceeds into compiler invocations. If not, return **BLOCKED** with a reproducible minimal graph case and precise observed stage.

## G2 — Real native protocol and Vapor HTTP integration

Once G1 succeeds, run **full package**, not isolated core:

- `swift build -c debug` and `swift build -c release` with strict Swift 6 concurrency/warnings-as-errors where supported.
- `swift test -c debug` and `swift test -c release` against the full `LiquidVaporTests` target; record test count and each suite (not just an exit code).
- Verify the actual `LiquidVaporRenderer: Vapor.ViewRenderer` compiler witness (`for(_:)` and generic `render(_:_: ) async throws -> View`).
- Compile public API sample from `Examples/MinimalVapor5.swift.example`; if it is outdated versus Vapor 5, fix the example and report the exact supported application setup.
- Complete the `Application.ServiceConfiguration(viewRenderer: .provided(renderer))` + `VaporTesting.withApp(services: ...)` route tests. Assert HTTP 200, expected HTML content type, exact UTF-8 bytes and proper `View`-to-response encoding.
- Verify concurrent 16 independent HTTP requests sharing a renderer and root template. Test request-sensitive values and prove secrets from headers/cookies/auth/session are **not implicitly projected**. Ensure no request object or mutable state leaks between calls.
- Verify missing template, strict filter failure, thrown host error, source capacity, conversion overflow and cancellation never produce a successful partial view. HTTP error status/code must be grounded in actual Vapor behavior, not assumed from old Vapor 4 examples.
- Keep the native real-Liquid 39-test baseline green. Add more HTTP cases only after the foundational tests run.

**Gate:** full-native compiler, route and request isolation proof. Source inspection or a signature shim alone is insufficient.

## G3 — Safety, conformance and report discipline

1. Test rendered `<...>` raw output and explicit `| escape` unchanged. No implicit HTML autoescape or reclassification as a new dialect.
2. Test callbacks and selected failure precedence: native Liquid errors and cancellation remain terminal, no `renderWithDiagnostics` fallback, no `Liquid.null` substitution for overflow/unsupported Codable.
3. Record capacity behavior at encoder/source/render boundaries and peak retained representations as **separate** measurements; do not claim end-to-end cumulative memory/work accounting. Arbitrary host `Encodable`/filter code is trusted.
4. Run optional full sanitizer tests only after successful full builds and with independently enough disk/valid toolchain; core ASan and TSan are already green. Report platform testing as executed or deferred.
5. Record scalar-equivalent partial-name resolution as an **open upstream semantic limitation**. Until upstream exact-key registry qualifies, make an explicit release policy proposal: either restrict supported names to a verified naming profile, or maintain a documented prerelease limitation. No undocumented canonicalization, rewrite, or silent upstream edit.
6. Keep source boundaries clean, dependency manifests truthful, MIT/Apache notices, no new network/file loading or template auto-caching.

## G4 — Return and control-tower authorization

Return a self-contained dated ZIP with:

- `STATUS.md` (PASS/PARTIAL/BLOCKED per gate) and exact source commit, parent SHA, changed files;
- `GRAPH_REPRO.md` with a 3-way matrix, instrumented stage, toolchain, cache/scratch paths (redacted where sensitive), exit codes, captured samples and **proven** cause if found;
- `Package.resolved` and a lock qualification declaration; all direct and transitive version pins;
- Debug/Release full-build and complete-test logs, original core regression receipts and compiler protocol witness;
- `VAPOR_HTTP_RESULTS.md` with status, media type, exact bytes, no-secret proof, isolation/cancellation/errors;
- capability matrix with observed vs deferred features; sanitizer/resource status; source/license audit;
- `UPSTREAM_RFC.md` for scalar-exact partial identities if needed, **without modifying Swift-Liquid**;
- `NEXT_GATE.md` bounded follow-up; exact SHA-256 manifest. Preserve earlier failures, don't overwrite success evidence.

**No merge, remote push, release tag, public claim of full Vapor support or deployment certification until these gates are reviewed and accepted.**

## Hard stop rule

If G1 remains blocked, **stop treating G2 as executed**. Return a high-quality minimal reproducer and environment report, preserve O0/O1 as PARTIAL, and propose the smallest toolchain/upstream resolver follow-up. Do not substitute stub tests, fake `Vapor.View`, alternate Vapor 4 interfaces, or invented test outcomes.
