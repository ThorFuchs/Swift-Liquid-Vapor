# Control-Tower Source and Return Review — O0.5

**Review completed:** 2026-10-16.
**Decision:** **O0.5 implementation accepted for its executed scope; R1 release-readiness work authorized as a proposal; no publication authorization.**

## Exact return identity

- Baseline commit: `c594cd30527bb725a31662144df5efcf0e4aaea5`.
- Returned worktree commit: `c1fea23150a9e82ee935db1b64f480be76ebb646` on `codex/o0-5-graph-native-vapor`; parent is baseline.
- `Package.swift`: tools 6.4, Swift 6 mode, macOS 26.2, product `LiquidVapor`, only two direct dependencies.
- Swift-Liquid 1.3.1 pinned `fb81cf4ff01f1bf098ceb5fff65638b1271294e0`.
- Vapor 5.0.0-beta.4 pinned `88754c79b3bb298e2ff2765b092691aae8c757b1`.
- Genuine resolver-generated `Package.resolved` SHA-256 `96607a33c9927fbc73932604c86343a667dd5c5aabb6783778f93566cc39394e` with 31 pins, including an origin hash.
- Final source/test/example snapshot SHA-256 `b11d8fdf872c7ba011809b264f4d7547abd712015d175fc50a0882849b4ba44c`.
- No remote pushes, tags, merges or publication claimed. The return records no Git remotes.

## Independent evidence checks performed here

1. ZIP CRC `None` (all entries readable); extracted all 804 file entries safely.
2. Verified **803/803** return manifest entries by full SHA-256 of extracted bytes, **zero failures**; manifest itself is the remaining file.
3. Created disposable bare Git repository; `git bundle verify` **PASS**, complete history includes returned commit and its parent.
4. Fetched returned branch from bundle and compared blob contents for `Package.swift`, `Sources/LiquidVapor/LiquidVaporRenderer.swift`, and `Tests/LiquidVaporTests/VaporIntegrationTests.swift`: byte-identical to the return's `source/` files.
5. Compared root and source `Package.resolved`: byte-identical; JSON contains 31 pins.
6. `git diff --check` baseline→returned commit **finds 11 trailing whitespace warnings** exclusively in development-only briefing/probe sources; `git diff --check` restricted to `Sources Tests Package.swift` **PASS**. Record as P3 hygiene to fix before a clean release artifact. Do not change shipping logic for this.
7. Reviewed returned command and test receipts for native Debug and Release. **Did not rerun native builds on the control-tower Linux host**.

## Native qualification and its limits

| Gate | Outcome | Qualifying evidence |
|---|---|---|
| Frozen source and upstream pins | **Pass** | package/source manifests; clean checkout audit |
| Official package-manager graph normal resolution | **Pass on selected host configuration** | Alternate installed Swift 6.4 PM with Xcode compiler/SDK/manifest libraries; 31-pin generated lock |
| Xcode bundled SwiftPM ordinary normal resolution | **Unresolved** | Vapor-only and combined probes timed out after bounded 480 s; no precise root cause proven |
| Full native Debug build/test | **Pass** | exit 0, 57/57 tests in 9 suites |
| Full native Release build/test | **Pass** | exit 0, 57/57 tests in 9 suites |
| Real ViewRenderer conformance | **Pass** | compiler witness symbols plus existential invocation |
| Full HTTP in-memory and TCP | **Pass in tested scope** | 16 successful + one failing concurrent request; exact bytes/status; 17-operation overlap |
| Failure and cancellation behavior | **Pass in tested scope** | negative model/operational cases; early & post-output cancellation; test-specific 500 status |
| Independent public consumer | **Pass compile** | source imports only `LiquidVapor` and `Vapor`; genuine 31-state graph |
| Core ASan/TSan evidence | **Preserved historical receipts** | 39/39 for unchanged eight core files, not newly rerun O0.5 |
| Full Vapor ASan/TSan | **Deferred** | no whole-package receipts |
| Minimum macOS 26.2 runtime | **Not tested** | run host macOS 27.0, SDK 27.2 |
| Remote/fresh-runner CI | **Not tested** | runner is self-hosted label, not proven provisioned |
| Invocation-wide memory / shared ledger | **Not qualified** | separate finite budgets, no adapter peak RSS study |
| Scalar-exact partial name lookup | **Not supported** | declaration ambiguity rejected; Swift `String` dictionary lookup remains canonical-equivalent |
| Copyright/initial publication | **Maintainer decision** | NOTICE explicitly pending; no release |

## What code inspection confirmed

- `Sources/LiquidVapor/LiquidVaporRenderer.swift`: immutable `LiquidVaporRenderer: ViewRenderer, Sendable`, `for(Request)` returns `self` without retaining Request. Both the generic `Encodable` method and `renderLiquid` use one common checked `String → Data → View` publication function.
- `Sources/LiquidVapor/LiquidVaporContextEncoder.swift`: checked iterative/recursive custom Codable admission, no JSON serialization or `AnyCodable`, exact key bytes, reject unsupported Date/Data/Decimal, integer overflow and nonfinite values. Host-provided `Encodable` may run arbitrary trusted code; this is not a sandbox or a full memory bound.
- `Sources/LiquidVapor/LiquidVaporTemplates.swift`: compiled immutable map, full supplied-source budget and root reservation, name validation and declaration collision rejection, explicit warning that Swift dictionary lookup can alias scalar-distinct names.
- `Tests/LiquidVaporTests/VaporIntegrationTests.swift`: exercises actual `Application.ServiceConfiguration(viewRenderer: .provided(...))` using `withApp`, raw/escaped Data output, in-memory and socket transports, cookies/headers/auth/session privacy, 17-operation barrier and 13 failing routes.
- `.github/workflows/ci.yml`: **uses `swift package resolve` directly** on a self-hosted runner, with no selected package-manager configuration or observed CI receipt. This is a distinct R1 work item because the bundled Xcode SwiftPM path was not qualified.

## Issues uncovered or sharpened during this review

**P0 — Reproducible release/CI toolchain.** The selected official release package manager + Xcode's native compiler works locally. The currently configured CI job still invokes its default `swift` resolver. Do not claim clean-clone reproducibility until the runner is provisioned and actual CI resolution/build/test completes. Do not treat a local manually warm cache as a cold reproducible build.

**P0 — Explicit release policy for partial-name aliasing.** `LiquidVaporTemplates` rejects canonically equivalent *declared* names, but `template(named:)` and the pinned engine's `include`/`render` maps rely on Swift `Dictionary<String,...>` equivalence. Arbitrary lookups can still select a canonically equivalent but scalar-distinct partial. A proposed ASCII-only **declaration** naming convention is not by itself proof of scalar-exact **dynamic lookups**. Support claims must be precise and maintainer-approved; otherwise block strict identity claims.

**P1 — HTTP failure disclosure.** Negative routes assert status 500 and absence of partial successful Views, but error-body bytes, response headers and exact failure redaction are not independently asserted. Add tests under production-like error-middleware configuration with secret sentinels. Avoid changing Vapor's error mapping without evidence/approval.

**P1 — Whole-package sanitizers and minimum runtime.** Full Vapor ASan/TSan was not executed; macOS 26.2 is a manifest minimum only. Schedule when sufficient disk/runner capacity exists; do not relabel historic core sanitizer results.

**P1 — Controlled allocation/resource evidence.** Separate budgets are finite and tested, but source/AST, boxes, `LiquidObject`, runtime object, final String and `View.Data` may overlap in memory. Peak retention and a single cumulative ledger remain unqualified. Do not imply memory-safety ceiling from individual logical quotas.

**P2 — Public sample and provenance.** The independent consumer was compiled, not a complete production service lifecycle exercise. Main tests cover the service integration. Check README accuracy, NOTICE copyright/Apache review, version/compatibility claims, exact-commit release archive and absence of machine-local paths in product docs.

**P3 — Hygiene.** 11 `git diff --check` warnings in development-only files; shipping source/tests are clean. A narrow mechanical cleanup suffices, with no history rewriting or deletion of evidence.

## Decision

**Accept O0.5 and retain `c1fea231` as the working checkpoint.** Move to R1 release qualification with a frozen scope. The Xcode-bundled SwiftPM root-cause investigation may continue independently, but cannot consume the entire adapter engineering programme now that a supported configuration has compiled and tested the actual product. Publication, tag, merge, upstream changes and broader feature work remain separately authorized actions.
