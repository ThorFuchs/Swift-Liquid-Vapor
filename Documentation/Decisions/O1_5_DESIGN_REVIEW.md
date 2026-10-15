# O1.5 design review — 2026-10-16

These are design decisions for the next focused wave, not implemented features.

## Codable product ownership

Keep the checked encoder in LiquidVapor for this release. A future upstream
`LiquidCodable` product is reasonable because the conversion has no Vapor types.
It would depend on the dependency-free Liquid target, not Foundation serialization
or Vapor. Propose an upstream review with the encoder contract and adversarial
vectors before moving any source. Date, Data and Decimal stay rejected by default;
custom Encodable implementations are explicit, trusted application conversions.
No decoding API is supplied or implied by this encoding bridge.

## Explicit request context

Keep `for(_:)` stateless. A future context builder could accept a Sendable,
application-defined projection such as a locale and public display name, then
combine it with a keyed model under a duplicate-key rejection policy. It must
define precedence explicitly and never retain Request, session, authorization,
cookies or all headers. Ordinary handler code already supports this projection;
no helper is needed to qualify O0/O1.

## Source preparation and loading

A possible `LiquidTemplateSource: Sendable` async protocol should return bounded
named UTF-8 bytes plus an opaque revision. A preparation operation validates names,
strict UTF-8, total bytes/count and every partial, then atomically publishes an
immutable bundle. Rendering receives only that prepared bundle. Caller-owned
sources must honor cancellation and document their own I/O and allocation bounds.

A filesystem implementation would require explicit root permission, resolved-path
containment including symlinks, an extension policy, bounded reads and source
depth, and a revision-based cache key covering the complete partial registry and
parser settings. Never publish a partly refreshed bundle. Cache eviction and
invalidation are separate O2 work; no loader or cache is added here.

## Escaping analysis

Raw Liquid interpolation keeps Shopify behavior. The pinned engine's inspection
API reports references and filters; it is not a contextual HTML safety proof.
LQ2 analyzer availability and its prospective escaping warnings are unqualified.
A future lint can flag unescaped output as advisory only, with source locations
and explicit suppressions; it must not rewrite output or treat arbitrary custom
filter results as safe HTML. HTML attributes, URLs, scripts and styles need their
own application policies beyond the ordinary `escape` filter.

## Vapor prerelease and release tagging

Keep both exact upstream commits. For any new beta or stable Vapor tag: inspect
the actual manifest, protocol, initializer, View response and VaporTesting APIs;
resolve and lock the complete graph; repeat native debug/release, concurrency,
error and resource tests. A stable upstream tag alone is not adapter qualification.
Use an adapter prerelease tag only after the gate dossier is accepted; publish
and merge require maintainer authorization. Linux and the macOS 26.2 runtime
floor require their own executed lanes; a newer macOS host does not prove either.

## Shared accounting proposal

O0/O1 has independent finite conversion and render quotas. A future cumulative
contract would need a per-invocation, cancellation-aware ledger with documented
units: value visits, UTF-8 bytes retained/copied, evaluator steps and output bytes.
Encoding charges reservations and finalization; the core would accept the same
ledger or an opaque prepaid context token to avoid double-count ambiguity.
Ownership/lifetime charges must cover key identity storage, box and finished
trees, runtime conversion, source registry scans, output String and View Data.
This needs a separately reviewed upstream API and instrumentation tests. It
still would not meter arbitrary application code, allocator overhead, RSS or CPU.
