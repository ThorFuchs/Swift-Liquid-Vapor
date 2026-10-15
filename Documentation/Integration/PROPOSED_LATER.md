# Optional future extensions — NOT authorized O0/O1 work

**O2 Source providers:** opt-in `LiquidTemplateSource: Sendable` protocol with async named source loading, sandbox and per-tenant authorization. Side-effect-free dry lookup and explicit caching policies; do not add implicit filesystem access to `LiquidEngine`.

**O3 Caching/preparation:** reusable immutable prepared bundle with versioned identity, invalidation and admission. Verify dynamic Liquid partial scope and resource accounting; not a generic mutable singletons cache.

**O4 Model conversion:** consider a Vapor-independent `LiquidCodable` in the Swift-Liquid ecosystem if there is third-party demand; keep numerical and Unicode limits explicit. Do not require Swift-JSON only to encode ordinary Swift models.

**O5 HTML security tooling:** schema-aware safe HTML lint and contextual escaping guidance in LQ2 language tooling, opt-in host profiles and safe trusted markup wrappers; never change Shopify core semantics silently.

**O6 Vapor 5 stable:** after stable Vapor release, deliberately update pins and compile/test API conformance; optionally support Vapor 4 as a distinct compatibility target/repo branch only after a separate cost decision.

**O7 Streaming output:** writer-based `LiquidEngine` interfaces if upstream adopts them, with backpressure/cancellation and partial HTTP-response failure semantics. No fake streaming API that buffers everything first and simply emits chunks afterward.
