# Codex engineering constitution — Swift-Liquid-Vapor

**This is a NEW repository. It does not own Swift-Liquid or Vapor.** Treat pinned upstreams as read-only unless the user separately authorizes a change to their own repos.

Read in this order: `CODEX_KICKOFF.md`; `Documentation/Architecture/CONSTITUTION.md`; `Documentation/Decisions/ADR-001-SEPARATE-REPO.md`; `Documentation/Architecture/CODABLE_BOUNDARY.md`; `Documentation/Architecture/VAPOR5_INTEGRATION.md`; `Documentation/Qualification/GATES.md`; `Documentation/Qualification/TEST_MATRIX.md`.

## Non-negotiable rules

1. Preserve Swift-Liquid's language, output, error, escaping, numeric and resource semantics. This is an adapter, not an alternate Liquid engine.
2. No Vapor imports, package dependencies, or platform bumps in Swift-Liquid as a consequence of this work.
3. Pin/record Swift-Liquid **1.3.1** and Vapor **5.0.0-beta.4** until a deliberate upgrade gate; don't compare or mix a moving `main` without documenting the exact commits.
4. Use Vapor 5's `Application.ServiceConfiguration(viewRenderer: .provided(...))` at initialization. Do not copy Vapor 4 `app.views.use` or `req.view` patterns.
5. `ViewRenderer.render(_:_: )` is `async throws` and `for(_:)` returns `any ViewRenderer`. Do not depend on global mutable request state or exposing `Request` to template code.
6. `LiquidObject` is the only bridge into the Liquid renderer. Reject unrepresentable Swift values, nonfinite numbers and duplicate keys; no `AnyCodable`, JSONSerialization, covert `Double` fallback or unchecked Codable reflection.
7. `Date`, `Data`, `Decimal` and custom host objects need explicit conversion strategies. The starter rejects them by default. Do not weaken that behavior silently.
8. Do not convert implicit HTML output to a safe/escaped alternative without changing the public contract and proving Shopify compatibility. Vapor `View` responds with HTML; templates must explicitly escape untrusted values.
9. Template sources remain caller-provided at O0/O1; no implicit disk/network access. A later loader must be explicitly permitted and sandboxed.
10. Native Liquid operational errors, cancellation, typed adapter admission failures and returned responses are distinct. Never return partial successful views or swallow operational errors with `try?`.
11. Bound adapter-owned allocation and work. The current custom encoder limits are **local**, not a verified single cumulative ledger across input conversion and LiquidEngine rendering; label the limitation truthfully.
12. New modifications must be supported by actual Swift 6.4 native builds and adversarial tests, including concurrent requests. If blocked by upstream APIs, return a concise upstream change proposal rather than editing the upstream silently.
13. Keep source attribution and licensing truthful; no vendored Liquid/Vapor implementation or copies of external source.
14. Do not start arbitrary caches, hot reload, multi-tenant data sources, editor integrations, SwiftUI, custom tags, HTML minification or standalone HTTP server.

## Return requirement

On completing gates O0/O1, deliver a self-contained dated ZIP with source commit, diff, actual toolchain commands and exit codes, tests and logs, capability matrix, decoding safety decisions, defects, upstream contract changes if needed and next focused wave. See `Documentation/Qualification/RETURN_PACKET.md`.
