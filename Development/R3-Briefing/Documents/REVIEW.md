# R2 Source and Evidence Review — Swift-Liquid-Vapor

**Input:** `Swift-Liquid-Vapor-R2-Return-2026-10-16.zip`
**Reviewed SHA-256:** `d958f276c7fd5f7b1bffc8654c2129dcc522a0b98eee56f7ed4871df6ae45d66`
**R2 HEAD:** `f9c85e8afcf81635eac1f8d26924dd8447c1e457` (branch `codex/r2-release-policy`)
**R1 parent:** `f4e6578204ea327df48263dac6c1f309cbbe7f75`
**R2 tree:** `6b1896b68f532c1b75b9c35f0f2c07481acbb25f`
**Scope:** user-supplied return evidence independently audited; real native Swift 6.4/Vapor execution is supported by Codex receipts, not re-executed in this Linux control-tower session.

## Gate disposition

| R2 gate | Disposition | Evidence / qualification limit |
| --- | --- | --- |
| G0 — Source/lock freeze | **PASS** | 21 source/test files match R1 SHA; direct/upstream and 31-pin lock unchanged; complete Git bundle |
| G1 — CI security | **LOCAL design PASS; REMOTE BLOCKED** | No PR trigger, 90 local trust-model combinations; actual service-side runner restrictions, repository and CI run not verified |
| G2 — Host error/logging example | **PASS in controlled example** | Host Debug/Release/ASan 5/5 tests (2 suites) each, 234 HTTP failure-response vectors, closed body/headers, synthetic secret exclusion; not a universally safe drop-in middleware |
| G3 — Unicode name policy | **DECISION BLOCKED** | A restricted prerelease or B scalar-exact core registry RFC; no owner approval; current runtime can canonical-alias |
| G4 — Sanitizers/platform | **PARTIAL** | Root Debug/Release/full ASan each 62/62 tests (12 suites); TSan compiler blocker tests=0; macOS 26.2 runtime not executed |
| G5 — Source/legal | **PARTIAL** | Full notice ledger for 31 graph packages / 55 notice/source files; owner license/contribution/distribution approval pending |
| G6 — Return | **PASS engineering** | Full source and tracked history, receipts and failure logs, R1 original preserved in archive, honest HOLD conclusion |

All qualified R2 root lanes operate on the same exact R1 21-file source/test map, SHA-256 `86d0aeae1e7db66c4650bd313e6c492a273814e8cbea77e4a0528200f4520b55`. Host example lanes are qualified on the same **separate** six-file source map. Do not add 62+5 test counts as if they were one test target; likewise 234 response fixtures are **vectors**, not 234 test functions.

## Independent checks performed for this review

- R2 ZIP CRC passed. **814/814** entries in its top-level `MANIFEST.sha256` individually rehashed and matched; there were **no unlisted entries**.
- Complete R2 Git bundle verified and fetched into a disposable bare repo; branch HEAD and tree agree with the return.
- R1→R2 `git diff --name-only -- Sources/LiquidVapor Package.swift Tests/LiquidVaporTests` yielded **no changes**. Thus R2 has not altered the shipping adapter or original root tests.
- Final R2 native report source/test hashes, package pins and CI/test credentials were inspected. Independent archive hash and source snapshot audit are recorded in `Evidence/REVIEW_RECEIPT.json`.
- Decoded all 234 host HTTP-response captures. Every payload was valid base64 and JSON with **exactly** `error`, `code`, `request_id`; its SHA-256 matched, request IDs were UUIDs and unique, Content-Type was JSON, Cache-Control `no-store`; all records assert `sentinel_absent=true`. The original real-TCP test source checks secrets separately. These are **structural replay checks**, not re-execution against Vapor or exposure to the unrecorded random sentinel literals.
- R2 case matrix: **21 PASS, 6 PARTIAL, 2 BLOCKED, 1 NOT_EXECUTED**, totaling 30 proposed scenarios. Owner status remains pending.

## Strong engineering result

- One library target and the same pinned 31 dependency graph; no new Liquid/JSON engine. Swift-Liquid 1.3.1 SHA `fb81cf4ff01f1bf098ceb5fff65638b1271294e0`; Vapor 5.0.0-beta.4 SHA `88754c79b3bb298e2ff2765b092691aae8c757b1`.
- Original `LiquidVaporRenderer: ViewRenderer`, `LiquidVaporContextEncoder` checked model conversion, immutable `LiquidVaporTemplates` admission and request-local runtime remain unchanged; no implicit template I/O or request-data projection.
- Actual TCP host-policy consumer: 26 error/failure responses in each of three app environments and three native lanes → 234 captured responses; 401/403/404 categories supported; 17 overlapping operations with one expected failing request; suspended filter and terminal cancellation path tested.
- Root and host Debug/Release and full ASan lanes green; no false TSan/macOS 26.2/external-CI qualification. Original R1 receipts retained unchanged, along with failed build attempts, disk-reserve stops and repaired compiler errors.

## Release-readiness gaps, including two source-level risks

### H1 — `HostErrorPolicy.install` unconditionally resets middleware (**new finding**)

The *development-only* host example at `source/Development/R2-HostPolicy/Sources/R2HostPolicy/HostErrorPolicy.swift` contains:

```swift
app.middleware = .init()
app.middleware.use(Boundary(export: export))
```

This explicitly discards the existing middleware pipeline. The example later appends its reviewed session/auth middleware, so its isolated tests can pass. **But a user applying `install` in a preconfigured Vapor application can silently remove unrelated existing middleware** (security, CORS, session, logging, compression, rate limit, tracing). A generic “call this on your app” production recommendation is therefore unsafe without showing and checking full ordering/composition. The code comment documents the reset, but the API shape `install(on:)` may invite misuse.

**R3 action:** investigate the actual Vapor 5 middleware order and design an explicit, auditable host composition protocol that either preserves existing layers or requires the host to construct/review the full middleware sequence. It must not claim it can safely add an outer boundary after an unknown existing error serializer. Test representative preexisting middleware sentinel and auth/CORS/headers. Keep changes in `Development/R2-HostPolicy`, not the shipping `LiquidVapor` target. If no safe generic composition exists, rename/restrict the helper and document the required fresh-app order rather than silently resetting arbitrary middleware.

### H2 — No-op global/ambient logger suppresses more than sensitive errors (**new finding**)

`HostErrorPolicy.logger()` returns `SwiftLogNoOpLogHandler`, while `withPolicyExample` binds this logger for the whole lifecycle. The separate closed `PublicErrorEvent` export is useful and intentionally contains no raw `Error`, `Request` or free text. **But a drop-in no-op logger also discards benign operational diagnostics, auditing and application-specific security events.** Tests prove no synthetic secret leakage in this controlled example, not that it satisfies a production observability contract.

**R3 action:** produce a host-owned structured allowlist exporter with explicit confidentiality vs observability tradeoffs. Test `Logger.current` emissions through hosting configuration under Debug/Release; avoid leaking arbitrary `Error.description` or header metadata. No global side-effect or hidden default in the adapter. Safe failures must be status/class/code based, not pattern substitution on raw exception text.

### H3 — Response rewriting of every HTTP ≥400 affects application-level semantics

The example catches both thrown errors **and already-returned failing responses**, replacing headers and body. It hardcodes a Bearer challenge on 401 and maps unknown statuses to 500. That can discard intentionally configured safe `WWW-Authenticate`, `Retry-After`, rate-limit, `Allow`, CORS or other response metadata, and may change 405/4xx semantics. Blanket forwarding of arbitrary headers is unsafe as well. A production policy needs a **typed, reviewed allowlist** of statuses and safe response headers, plus a strategy for already-handled responses and middleware ordering.

**R3 action:** test expected statuses and approved safe headers (including 405, 429 and 503), redirects and preflight handling where applicable; decide behavior rather than silently promoting the controlled example to production integration.

### C1 — Remote runner remains unverified

R2 workflow selects protected `main`/dispatch, requires opt-in, uses read-only token and pinned actions, and locally evaluates 90 event/reference combinations. **GitHub service-side runner-group restrictions and actual hosted execution remain unverified**; the return's CI report has null URL/run ID and `git remote -v` is empty. `github.ref_protected` and a workflow predicate do not prevent a malicious authorized contributor from modifying a trusted branch workflow; the service-side trust policy and runner isolation must be independently secured. GitHub's current docs caution against persistent self-hosted runners for public code; prefer ephemeral clean workers or selected-workflow restrictions with protected ref.

### N1 — Exact template-name identity remains open

Root and nested `include`/`render` lookups use Swift dictionary `String` equality. Existing `ScalarKey` protects *object properties* but not the `TemplateLoader` map. Real counterexamples distinguish U+00E9 versus `e\u{301}` and `K` versus U+212A, including `.liquid` fallback. An exact allowlist at the root does **not** prove nested dynamic name safety. Stable/general-purpose exact naming calls for an upstream registry API and separate Swift-Liquid review.

### S1 — Full ThreadSanitizer and minimum OS remain unqualified

TSan did not execute tests; pinned Swift Collections 1.6.0 under the selected Swift 6.4 instrumentation emits a lifetime-dependent deinitializer diagnostic in `RigidDeque+Consumption.swift`. The failure has a standalone sanitized upstream draft and one-pin repro. It is **not proof of a data race in LiquidVapor**, nor a TSan pass. ASan full suites remain PASS. The package declares macOS 26.2 but has only run on macOS 27.0 arm64. Do not silently treat deployment target or simulator compilation as runtime evidence.

## Overall decision

**Accept R2 as a complete, honest engineering return for the tested scope and maintain PUBLIC RELEASE HOLD.** The next development work should first correct the potentially misleading host-policy example composition; simultaneously prepare a precise scalar-exact upstream RFC and owner/CI decision sheet. Do **not** order another large round of native tests merely to accumulate green counts; rerun core regressions after any relevant change. No remote/publication/toolchain/source upstream mutation without explicit authorization.
