# Functional / adversarial test matrix

The source includes initial tests. The following is the **complete acceptance matrix**, not a claim they have all been executed.

| ID | Domain | Case | Expected |
|---|---|---|---|
| E01 | Encoding | Struct with string, Bool, signed Int, finite Double, array | Correct typed LiquidObject |
| E02 | Encoding | Nested `[String:[Int]]` | Preserves structure |
| E03 | Encoding | Keyed optional `.none` | Key absent |
| E04 | Encoding | Explicit `encodeNil` | Key present with `.null` |
| E05 | Encoding | Top-level array / scalar | `modelNotKeyed` |
| E06 | Encoding | `UInt64.max` outside host `Int` | Typed overflow error |
| E07 | Encoding | Signed `Int64` and `UInt64(Int.max)` edges | Exact or typed error |
| E08 | Encoding | Infinite or NaN Float/Double | Typed nonfinite error |
| E09 | Encoding | `Float` within range | Exact Float→Double bridge |
| E10 | Encoding | `Date`, `Data`, `Decimal` | Explicit unsupported strategy error |
| E11 | Encoding | Duplicate emitted CodingKey | Typed duplicate, no last wins |
| E12 | Encoding | Unicode scalar-distinct composed/decomposed CodingKeys | Both entries retained (no Swift Dictionary conflation) |
| E13 | Encoding | `superEncoder` and nested key/unkeyed containers | Correct structure or typed error; no unbounded failure |
| E14 | Encoding | Custom Encodable throws mid-container | No completed LiquidObject/View |
| E15 | Encoding | Depth, node and string bytes: exact/under/over limit | Inclusive finite admission |
| E16 | Encoding | Cancellation during large conversion | CancellationError propagated |
| T01 | Templates | Named root and optional `.liquid` suffix | Root correctly selected |
| T02 | Templates | Path traversal (`../`) or absolute path (`/`) | Typed rejection |
| T03 | Templates | Duplicate and canonical alias key collision | Typed rejection |
| T04 | Templates | `a` and `a.liquid` ambiguity | Typed rejection |
| T05 | Templates | Whole-bundle partial source length + selected root | Capacity correctly checked |
| T06 | Templates | Empty, malformed source, unsupported Liquid syntax | Parser error, no bundle |
| T07 | Templates | Root includes/renders named partial | Native Liquid scope correctness |
| T08 | Templates | Dynamic partial missing or cycle | Native failure/resource handling |
| T09 | Templates | Key Unicode canonical-equivalent reference mismatch | Documented limitation and/or upstream issue |
| V01 | Vapor | Initialize Application with `.provided` | Native beta4 service binding |
| V02 | Vapor | GET route returns correct bytes, HTTP 200, text/html | Response verified by VaporTesting |
| V03 | Vapor | Explicit `| escape` and raw interpolation | No implicit autoescaping |
| V04 | Vapor | Invalid raw HTML contexts, collection data and custom filters | Documented escaping boundary |
| V05 | Vapor | 16+ concurrent responses from same renderer | No state leak or output interleaving |
| V06 | Vapor | `for(request)` creates no implicitly readable cookies/auth/header | Request isolation |
| V07 | Vapor | Missing named view | Typed error; no success HTTP view |
| V08 | Vapor | Native quota failure / parser error / custom filter exception | Proper error propagation |
| V09 | Vapor | Canceled request | No successful completed View after cancellation |
| V10 | Vapor | No environment files/network/sockets loaded by adapter | Offline-only proof |
| M01 | Resource | Retained templates + model tree + String + output Data | Honest logical/peak memory distinction |
| M02 | Resource | Application model executing arbitrary `encode(to:)` | Trusted-code limitation documented |
| M03 | Platform | macOS26.2 Swift6.4 debug/release | Qualified; Linux separately |
| M04 | Legal | Both upstream packages fetched, no vendored code, correct notices | Verified |

**Fixtures are illustrative, not a complete Shopify conformance suite.** Swift-Liquid's own independent language tests remain the authority on Liquid semantics; do not copy its suites into this repo or invent standalone Liquid behavior.
