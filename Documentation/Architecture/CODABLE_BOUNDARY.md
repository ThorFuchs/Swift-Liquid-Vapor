# `Encodable` → `LiquidObject` contract

The Vapor 5 `ViewRenderer` interface takes `some Encodable`, while Swift-Liquid's public rendering context is `LiquidObject`. The adapter therefore needs a **checked mapping** rather than reflection over arbitrary native objects or a lossy `JSONEncoder → LiquidValue(json:)` roundtrip.

## Starter mapping

| Swift model value | LiquidValue | Policy |
|---|---|---|
| `Bool` | `.bool` | Exact |
| `String` | `.string` | UTF-8 byte-charged, no Unicode normalization |
| Signed/unsigned fixed-width integers | `.integer(Int)` | Only if representable in host `Int` |
| Finite `Float` / `Double` | `.number(Double)` | Float → Double exact conversion; no claims of decimal arithmetic |
| Optional missing keyed member (`encodeIfPresent(nil)`) | Absent | Do not emit null |
| Explicit `encodeNil` | `.null` | Distinct from absence |
| Arrays | `.array` | Ordered, finite, checked recursive admission |
| Keyed containers | `.object(LiquidObject)` | Preserve key emission order, detect duplicate exact scalar spelling |
| Top-level scalar/array | Error `modelNotKeyed` | Vapor view context must be keyed |
| `Date`, `Data`, `Decimal` | Error `unsupportedModelType` | Require explicit user strategy; never guess formatting/precision |
| `Int64/UInt64` outside native `Int` | Error `modelNumberOutOfRange` | No fallback through `Double` or string |
| Nonfinite float | Error `nonfiniteModelNumber` | No NaN/Infinity |

Swift `String` canonical equality is not strict Unicode scalar identity. The encoder rejects duplicate raw UTF-8 names *before* constructing a LiquidObject. When data starts from `[String: T]`, two canonically equivalent keys may have already coalesced before encoding; the adapter cannot reconstruct information lost upstream. Use custom CodingKeys or exact-value sources where scalar-distinct names matter.

**No arbitrary object introspection.** Custom `Encodable` implementations may execute arbitrary synchronous work and may perform their own nested conversions. The adapter's finite counters apply to calls/objects it owns, not unbounded side effects in arbitrary user `encode(to:)` implementations. Treat models as trusted application code.

## Implementation and caveats

The starter uses private invocation-local reference boxes to support `Encoder`'s nonthrowing `nestedContainer` methods. Such methods cannot report errors directly; the state captures the first failure, including cancellation and host exceptions and throws it at final admission. No unfinished tree escapes. Primitive and nested containers use checked value visits, depth and cumulative UTF-8 key/string charges. Some visit accounting is intentionally conservative (keyed/unkeyed child reservation and encoded scalar can both be charged); these numbers are *quotas*, not exact serialized-node counts.

This is **not** a single work meter composed with Swift-Liquid's `LiquidLimits`; the Liquid engine still performs its own checked runtime context and rendering admission. Auditing the full operation's peak retained memory and cumulative work is an O1 release requirement before claiming such a guarantee.

## Corner cases Codex must verify

- Repeated `CodingKey` under distinct paths, duplicate Unicode scalar keys, composed/decomposed name distinctions.
- Structs implementing nested keyed/unkeyed containers and `superEncoder`.
- Synthesized Codable with optional nil, arrays of optional values, nested dictionaries, empty keyed object, top-level array rejection.
- Custom Encodable throwing mid-object, no partial view.
- Boundary conditions for `Int.max`, `Int64.min`, `UInt64.max`, negative zero, `Double.infinity`, `Float.nan`, date/data/decimal.
- Huge strings, extreme nesting, massive arrays and cancellation.

## Proposed future strategies

An opt-in Date strategy (`iso8601`, explicit formatter), Data strategy (`base64`, `reject`), and numeric strategy (future exact decimal subtype only if Swift-Liquid supports it) require separately versioned defaults and tests. Do not silently add them to make Swift's Encodable feel more permissive.

Admission failures remain terminal even when application model code catches an encoder error. Object/array storage mutates invocation-local buffers directly; exact UTF-8 duplicate detection uses a hash set, without repeated whole-container copying or linear duplicate scans. Finalization retains both box storage and the finished tree temporarily. These extra buffers are not an RSS guarantee.

Native Swift 6.4 also admits Int128/UInt128 only when exactly representable in Int. `maxDepth` is restricted to 1...128 and bounds both coding-path tree depth and active generic encode delegation (including same-path single-value wrappers). Wrapper-heavy custom encodings may therefore consume depth without adding a Liquid tree level. This prevents adapter-driven single-value recursion from exhausting the stack; arbitrary model code that recurses without calling the encoder remains trusted host work.

The checked scalar mapping is kept outside the recursive generic encoding frame (`@inline(never)`). A native AddressSanitizer regression exposed stack exhaustion when all scalar-cast temporaries remained live in repeated single-value delegation; the focused regression passes after this split. Completed final full-suite lane results are recorded in the return packet.
