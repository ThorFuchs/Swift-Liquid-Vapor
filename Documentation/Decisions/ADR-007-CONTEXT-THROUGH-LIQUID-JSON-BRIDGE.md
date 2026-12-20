# ADR-007 — Contexts through Swift-Liquid's JSON bridge

**Status:** accepted 2026-12-20; carries out the maintainer's 2026-12-13 plan to rebuild the adapter on Swift-Liquid 4.0 and drop its own encoder. Supersedes [ADR-002](ADR-002-CONTEXT-ENCODING.md).

**Context:** ADR-002 kept a private 450-line `Encoder` that built a `LiquidObject` directly, because Swift-Liquid 3's JSON reader turned integers outside `Int` into a `Double` and the adapter did not want a Swift-JSON dependency. Swift-Liquid 4.0 depends on Swift-JSON itself and ships `LiquidObject(encoding:options:numbers:)`: Swift-JSON's `JSONValueEncoder` builds the value without reflection, and Liquid converts it under an explicit number policy. The default policy requires integers to fit `Int64` and throws with the JSON Pointer of a rejected number. That removes ADR-002's reason for a separate encoder.

**Decision:** `LiquidVaporContextEncoder` keeps its name (ADR-006 keeps names equal across lines) but becomes a thin value over `LiquidObject(encoding:)`. It holds Swift-JSON's `JSONCodingOptions` and a `LiquidJSONNumberPolicy`. Its defaults are Swift-JSON's `.balanced` limits, `Date` as ISO 8601 text (which Liquid's `date` filter reads) and `Data` as Base64. The package names Swift-JSON as a direct dependency because `JSONCodingOptions` appears in the public API.

**Consequences:**

- About 450 lines of encoder and its adversarial tests leave the adapter; encoding behavior is tested where it lives, in Swift-JSON and Swift-Liquid.
- Encoding failures are `LiquidJSONError` (with a JSON Pointer where Liquid has one) or the model's own error. The eleven model-related `LiquidVaporError` cases are removed.
- `Date`, `Data` and `Decimal` are no longer rejected: dates become ISO 8601 text, data becomes Base64, and decimals follow the number policy. Applications that need another representation pass their own `JSONCodingOptions`.
- Limits are Swift-JSON's `JSONLimits` (`options.limits`) instead of the adapter's own node, depth and byte counts.
- The adapter follows the Swift-JSON major that Swift-Liquid uses. An application that also uses Swift-JSON-Vapor needs both packages on the same Swift-JSON major.
