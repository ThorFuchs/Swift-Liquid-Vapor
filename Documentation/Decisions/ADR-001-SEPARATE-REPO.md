# ADR-001 — Standalone Swift-Liquid-Vapor repository

- **Status:** Accepted control-tower architecture decision, 2026-10-16.
- **Context:** Swift-Liquid 1.3.1 is dependency-free, portable Swift 6.4 with an executable CLI. Vapor 5 beta 4 brings a newer macOS and platform baseline and a larger transitive server-dependency graph. Leaf's Vapor integration is similarly separate from its LeafKit rendering engine.
- **Decision:** create `Swift-Liquid-Vapor` as an independent Git repository and SwiftPM package exporting exactly one library product, `LiquidVapor`.
- **Direct imports:** `Liquid` from Swift-Liquid and `Vapor` from Vapor. `VaporTesting` only in tests. No alternative JSON/Liquid semantic engine.
- **Benefits:** release/version isolation, core portability, independent integration CI, compatibility gates and security threat model.
- **Costs:** another repo, coordination on pinned Liquid APIs, a small amount of duplicate documentation/CI.
- **Rejected:** a Vapor-dependent target inside Swift-Liquid's package manifest (would expand dependency resolution even if product not used); copying Leaf's parser/runtime; folding Vapor 5 concepts into a generic Liquid `Environment` prematurely.
- **Future amendment:** a Vapor-agnostic `LiquidCodable` product could move into Swift-Liquid under a separate reviewed upstream proposal; keep initial adapter self-contained.
