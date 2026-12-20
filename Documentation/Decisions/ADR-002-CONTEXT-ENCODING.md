# ADR-002 — Explicit checked context encoding; no JSON roundtrip

**Status:** superseded by [ADR-007](ADR-007-CONTEXT-THROUGH-LIQUID-JSON-BRIDGE.md) (2026-12-20) with Swift-Liquid 4.0.

**Decision:** implement a small private Swift `Encoder` protocol adapter producing `LiquidObject` directly, returning typed failures for values Swift-Liquid cannot exactly accept. Do not use `JSONEncoder` → `LiquidValue(json:)` as the primary bridge because Swift-Liquid's JSON input reader converts values outside native `Int` to finite `Double`, potentially losing integer identity. Do not add a mandatory Swift-JSON runtime dependency to this thin integration just to serialize a model.

**Alternatives rejected:** unbounded Mirror/reflection, `JSONSerialization`/`NSNumber`, treating `UInt64.max` as `Double`, falling back to String for overflow, silently dropping dates/data, new arbitrary-precision numeric extension to the Liquid language.

**Tradeoffs:** private container/box implementation needs rigorous `Encoder` conformance tests. Numeric bounds and unsupported Foundation values are explicit. Custom `Encodable` implementations may still choose their own serialization and are trusted application code. JSON numeric equivalence is not a Liquid language guarantee.

**Future:** a general `LiquidCodable` optional product within Swift-Liquid, if justified by independent clients; proposed change must be reviewed separately and must not pull Vapor into the core package.
