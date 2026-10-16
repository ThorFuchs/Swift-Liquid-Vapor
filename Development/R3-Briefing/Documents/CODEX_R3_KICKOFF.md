# Codex R3 Implementation Brief — Composable Host Policy & Exact-Name Preparation

**Target:** Existing standalone `Swift-Liquid-Vapor` worktree and its R2 sibling `Development/R2-HostPolicy`.
**Starting commit:** `f9c85e8afcf81635eac1f8d26924dd8447c1e457` on `codex/r2-release-policy`.
**Status:** approved *proposal for next bounded wave*, not an order to alter upstream Swift-Liquid/Vapor or publish.

## Mission

Close **one real production-integration weakness** in the development-only host-policy example (middleware composability) and produce a **reviewable exact-identity registry RFC** for a future Swift-Liquid upstream sprint. Preserve all R2 qualified source/lock/host tests. CI/TSan/macOS minimum/publication remain conditional on prerequisites and maintainer decisions; do not invent remote or unsupported evidence.

## Freeze before changing anything

- Swift-Liquid `fb81cf4ff01f1bf098ceb5fff65638b1271294e0`, release **1.3.1**.
- Vapor `88754c79b3bb298e2ff2765b092691aae8c757b1`, **5.0.0-beta.4**.
- Genuine root `Package.resolved` SHA-256 `96607a33c9927fbc73932604c86343a667dd5c5aabb6783778f93566cc39394e`, **31 pins**. Host lock differs in origin hash only and matches all complete pins.
- R2 source commit `f9c85e8afcf81635eac1f8d26924dd8447c1e457`, tree `6b1896b68f532c1b75b9c35f0f2c07481acbb25f`.
- R2 input archive SHA-256 `d958f276c7fd5f7b1bffc8654c2129dcc522a0b98eee56f7ed4871df6ae45d66` and its **814 passing SHA-256 manifest entries**.
- Root 62 Debug + 62 Release + 62 full ASan; separate host 5 Debug + 5 Release + 5 full ASan; 234 host response vectors. Do not combine test counts as one target. These are *R2 receipts*, not automatically rerun after changes.

## R3-G0 — Source reconciliation

1. Inspect `git status`, current source/lock SHA, active worktrees and concurrent Codex branches. Pin compiler/SDK and R2 logs. Start a new local branch or worktree; preserve R2 immutable evidence/history.
2. Review actual Vapor 5 `Application.middleware` ordering, default `ErrorMiddleware`, `LogMiddleware` and `ServiceConfiguration` behavior at the frozen Vapor SHA. Do **not** assume a middleware ordering solely from R2's passing controlled tests.
3. Verify the pinned Swift-Liquid `ScalarKey` and `TemplateLoader` APIs at release 1.3.1; no upstream code changes from this worktree.
4. Record no external remote/runner configured unless newly verified; no broad debug log or private-path export.

## R3-G1 — Fix the host-policy *example* integration boundary

The current standalone example resets middleware:

```swift
app.middleware = .init()
app.middleware.use(Boundary(export: export))
```

This intentionally removes existing default middleware in its *fresh application*, but it is unsafe to portray as a general `install(on:)` method for preconfigured hosts. Determine exactly which composition patterns Vapor 5 supports.

**Deliver one of these, justified by source and tests:**

- **Preferred:** an explicit host-side composition/configuration factory that requires the application to declare/review middleware from the outset, correctly orders the outer boundary, and neither silently discards nor duplicates existing authorization, session, CORS, rate-limit, tracing and error middleware; or
- **Safe restrictive alternative:** rename/document the method as **fresh-app initialization only** and throw/reject when the program cannot guarantee correct order. Provide a complete example listing middleware to preserve. No hidden automatic reset of an unknown preconfigured pipeline.

Also address the logger trade-off: `SwiftLogNoOpLogHandler` prevents leakage of arbitrary log messages but suppresses legitimate diagnostics. Maintain a closed typed `PublicErrorEvent` projection, supply an auditable host-owned logging guide/exporter, and test what happens to expected application log events (e.g. auth/audit failure, request ID, allowed status). Do not emit raw `Error.description`, `Request`, principal, cookies or bearer headers. No global logger bootstrap from the shipping adapter.

**Response handling:** currently every `Response.status >= 400` is reconstructed, and a hardcoded `WWW-Authenticate: Bearer realm="example"` is added to all 401s; unknown 4xx becomes 500. Define *intentional* host-level status and approved safe-header policies, including 400/401/403/404/405/413/415/429/503, CORS preflight, `Allow`, `Retry-After`, `WWW-Authenticate` and rate-limit headers. Preserve safe metadata only through a typed/allowlisted host decision; never forward arbitrary headers or private AbortError reason. Keep response JSON closed and secret-free. Tests must show existing unrelated host middleware is not lost.

**Non-goals:** no automatic production middleware in `Sources/LiquidVapor`, no global HTML escaping, no generic request authorization package, no transitive dependency changes.

## R3-G2 — Qualify the change at native TCP boundary

Write fresh `Development/R2-HostPolicy` Swift Testing fixtures against real Vapor 5. Initial must-pass: an existing middleware that changes an allowed response header or tracks side effects still fires with the host error boundary, and sensitive middleware output is not leaked; authentication/session checks remain effective. Cover 401 challenge and 405 `Allow` policy, 429/503 retry metadata, CORS handling, redirects where applicable, intentional returned 4xx/5xx versus thrown errors, and unsupported statuses. Test `.development/.testing/.production` and Debug/Release; if a response type cannot be safely supported, return a clear host example limitation.

Re-run host Debug/Release after example changes; re-run full host ASan where qualified and disk permits, and root 62-test regression if any adapter files change (ideally none). Preserve the fixed-envelope, no-secret, typed event and suspended cancellation contracts. No synthetic raw secret should reach response body/headers/exported logger. Native test logs must include actual source/lock digests and process exit statuses.

## R3-G3 — Scalar-exact registry RFC, **not upstream implementation**

Use `Documents/SCALAR_EXACT_REGISTRY_RFC.md` to prepare an engineering-ready proposal against the pinned Swift-Liquid source. Specify the additive public type or overload, internal source map changes, literal and dynamic include/render, exact UTF-8 lookup, suffix fallback, member order, duplicate admission, existing legacy dictionary API compatibility, resource/cancellation/reporting, and a full conformance matrix.

Run the supplied standalone `Reference/ExactNameProbe.swift` to demonstrate the distinction between Swift canonical `String` equality and exact UTF-8 spelling. This proves a **language/collection property only**, not an engine fix. Prepare a separate upstream task packet for Swift-Liquid Codex, **without changing upstream sources or automatically filing a PR**. Existing adapter must continue to document restricted name behavior. No adapter-only `strict` flag unless the entire nested resolution path is genuinely checked.

## R3-G4 — CI and release decision preparation

GitHub remote/runner remains a true external prerequisite. Review the locally hardened workflow trust matrix and consult GitHub runner security docs. Prepare an operator checklist for either a trusted selected-workflow **ephemeral** runner or a restricted protected-main persistent runner whose service-side runner group is demonstrably limited; explain the trade-offs. Do not enable workflow, create remote, push, change settings or execute untrusted PRs without authorization. If remote absent, return `EXTERNAL_CI: BLOCKED` and no run URL.

Keep full TSan as `BLOCKED: compiler failure before tests` and macOS 26.2 runtime `NOT_EXECUTED` unless an approved compatible toolchain and real target host become available. Do not re-run historical expensive diagnostics pointlessly or modify the pinned graph. The separately prepared TSan issue remains draft unless the user explicitly approves posting. Copyright, NOTICE, contributor/distribution legal review and any public beta/stable claim remain pending maintainer approval.

## R3-G5 — Return packet

Return an evidence-bearing ZIP (see `Documents/RETURN_CONTRACT.md`) with exact source/diff, any changed development-only host files, new native receipts, middleware contract and source excerpts, complete name-RFC, CI/operator matrix, unchanged product API and frozen pin proofs, TSan and minimum-runtime truth, resolved maintainer decisions and explicit `GO/HOLD` branches. Preserve all original R1/R2 failure receipts, with no history rewriting. **No push, merge, initial release, tag or package publication.**

### Stop rules

- If no safe middleware composition API exists, **do not hide the reset**. Restrict example, document fresh-app-only ordering and return a narrowly scoped limitation instead.
- If host policy cannot preserve auth status/headers without leaking sensitive data, keep `HOST_PRODUCTION_POLICY: BLOCKED`; don't convert every unknown case into a misleading success.
- If an exact-name solution requires Swift-Liquid internal changes, stop at RFC; **do not patch the upstream** in this session.
- If remote CI/TSan/macOS26.2 unavailable, report accurately; don't create fake receipts or chase unrelated features.
