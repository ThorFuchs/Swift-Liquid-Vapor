# LiquidVapor architecture constitution v1.0

**Status:** normative constraints; O0.5 native engineering accepted, R1 release
hardening tracked separately. No public release conformance claim.

**LV-001 Dependency direction.** `LiquidVapor` imports `Liquid` and `Vapor`; Swift-Liquid imports neither `LiquidVapor` nor `Vapor` and retains zero external SwiftPM dependencies.

**LV-002 ViewRenderer contract.** Conform to Vapor **5** `ViewRenderer: Sendable`: `for(_ request:) -> any ViewRenderer`, `render(_ name: String, _ context: some Encodable) async throws -> View`. Service configuration is supplied to `Application.init(... services:)`, not mutated via Vapor 4 `views.use`.

**LV-003 Semantic authority.** Standard Shopify Liquid parsing, scopes, tags, filters, strictness, error recovery, cancellation, output and limit semantics are exclusively owned by Swift-Liquid's `LiquidEngine` and `LiquidTemplate`. No alternative parser, template evaluator or shims in the shipping product.

**LV-004 Source admission.** O0/O1 template sources are explicit, immutable and parsed before serving requests. No automatic disk, network, database or credential access; no template path traversal; duplicate/ambiguous aliases fail construction.

**LV-005 Request isolation.** Shared renderer, compiled templates and engine are `Sendable`. Per-call Encodable boxing and runtime scopes never cross invocation boundaries; Vapor `Request`, cookies, auth, sessions and headers are not implicitly exposed.

**LV-005a Render scope.** With Swift-Liquid 2.0.0, isolated
`render` partials retain original host inputs while hiding caller-local
assignments; explicit bindings are available. This deliberately differs from
the former 1.3.1 baseline and does not authorize arbitrary template access or
make template scope a security boundary.

**LV-006 Typed context.** Ordinary model encoding produces typed `LiquidObject` values and must reject overflows, nonfinite values, unsupported Foundation types, exact decoded duplicate keys, incomplete encoding and unacceptable depth/size. The separately authorized rich route accepts the core-owned admitted `LiquidSystemEnvironment` directly; it does not flatten or re-encode it. Canonical-equivalent Swift strings cannot silently substitute for scalar-distinct keys.

**LV-007 Missing vs null.** Missing keyed fields are absent; explicit `encodeNil` is `.null`. Avoid constructing keys from `Dictionary` where distinctions have already been lost. Defaults not invented.

**LV-008 HTML semantics.** Default Liquid output is not contextually autoescaped. Returning Vapor's HTML `View` is not an implicit escaping promise. Document `escape`, add HTML threat-model tests, and ensure no special-case collection bypass.

**LV-009 Errors.** Adapter failures are typed `LiquidVaporError`. Native syntax/runtime errors, thrown custom-filter exceptions and cancellation propagate unchanged. No successful partial `View` publication after failure.

**LV-010 Finite resource limits.** Encoder/tree and template bundle have local capacities; LiquidEngine separately owns render budgets. No false end-to-end cumulative metering, RSS or CPU limits claimed before proven. Check allocations, integer arithmetic and string byte counts before admission.

**LV-011 Async work.** No blocking loop on Vapor's request executor, no synchronous remote/network template IO. Async operations propagate cancellation before response delivery. Future host adapters must be explicitly `Sendable` and bounded.

**LV-012 Released baseline and stability.** The original qualification used Liquid 1.3.1 and Vapor 5.0.0-beta.4; the 30 October local integration used unreleased Liquid `902ecad`. The current integration selects released Liquid 2.0.0, commit `390016a96a64a558bdc7844a0a456bf601156307`, and Vapor 5.0.0-beta.4. Each selected graph requires its own qualification; no forward compatibility promise or adapter release approval follows.

**LV-013 Ownership, tests, documentation.** Source belongs to new sibling repo. Required native Swift6.4 build, Vapor route integration, tests, accuracy of version claims and issue logs. Research/shim tests are insufficient for public release.

**LV-014 Scope.** O0/O1 = in-memory compiled bundle, checked Encodable conversion, RenderView, tests. No generic loader/caches, Vapor4 dual support, additional escaping dialect, Form DSL, SwiftUI, editor server, ORM bridge or HTMX integration before later explicit approval.
