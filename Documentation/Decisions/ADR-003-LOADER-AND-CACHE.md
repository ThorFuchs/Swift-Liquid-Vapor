# ADR-003 — Explicit in-memory template registry; no implicit I/O in MVP

**Decision:** compile template source in a bundle at startup and pass that immutable map to `LiquidEngine.render`. No file/network/database loader and no shared mutable LRU inside `LiquidVapor` in O0/O1.

**Why:** Swift-Liquid already accepts reusable parsed `LiquidTemplate` and explicit partial maps. A Vapor-facing plugin does not need to replicate LeafKit's `LeafSource`/`LeafCache` before integration itself is proven. Unbounded IO would expand the security and resource surface.

**Future O2:** compare async source protocol, sandboxed file loader and bounded request-scoped cache against direct explicit source maps; stable key identity, symlink/tenant isolation, TTL/invalidation, error/cancellation behavior and compatibility with dynamic Liquid includes must be proved. Cached compilation must not change source or syntax modes or share mutable render state.
