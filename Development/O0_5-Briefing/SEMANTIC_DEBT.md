# Semantic debts and explicitly deferred work

The next wave is O0.5 graph/native integration, **not** a general feature sprint. The following items are tracked to avoid silent assumptions or premature upstream edits.

## S1 — Partial identity and Unicode aliases (release decision needed)

Swift-Liquid 1.3.1 accepts `[String: LiquidTemplate]` for named partials and performs ordinary `String` dictionary lookup. Swift standard `String` equality can consider canonically equivalent Unicode spellings equal. Unlike Swift-Liquid's `LiquidObject` `ScalarKey` property map, the partial name lookup does not preserve distinct exact decoded Unicode scalar sequences. The companion rejects colliding declarations, but does not prevent a differently-normalized **requested** name from resolving to the retained declaration.

**Recommendation:** issue an upstream RFC for a scalar-exact ordered `LiquidTemplateRegistry` with checked admission, preserving current dictionary API for source compatibility; do not implement or release from this companion workstream without separate authorization. In the meantime, choose and document a safe, test-backed prerelease naming policy, such as a deliberately restrictive filename subset, or clearly document the aliasing limitation. Neither source-key normalization nor arbitrary coercion is an acceptable hidden fix.

**Proof tests:** composed `é` and decomposed `e` + U+0301 declarations as distinct names, references with each exact spelling, canonical-alias requests with only one declaration, true duplicate rejection, `.liquid` suffix ambiguity, basename/path collisions, nested include/render behavior, no change to source/order/cancellation limits. This is a semantic compatibility issue, not automatically an exploit.

## S2 — Codable should perhaps move to upstream `LiquidCodable` (RFC only)

The new encoder is reusable in non-Vapor applications. Long-term, it might be an optional `LiquidCodable` target within Swift-Liquid, depending only on the core Liquid target. But **do not relocate it in O0.5**. Before moving, settle exact-key policy, chosen integer/decimal representability, output policy, supported source formats, cross-platform Foundation import constraints, invocation meter and a stable public encoding error model. Preserve unsupported Date/Data/Decimal by default and avoid JSON roundtrips or reflection fallbacks.

## S3 — Cumulative resource accounting (separate design gate)

Current encoder `Limits` and Liquid `LiquidLimits` are independent. Combined ownership includes caller-allocated model, encoding work/boxes/key bytes, completed values, runtime representation, compiled partials, output String, `Data` copy and Vapor HTTP response. Purely summing counters risks double-counting, omission and false memory promises. A shared work ledger or opaque prepaid context contract requires a separate upstream/companion design review, source/protocol changes and specific benchmark allocation evidence. Arbitrary trusted `Encodable`/filter work is not sandboxed.

In O0.5 retain honest *local* budgets and cancellation behavior. Do not publish a single cumulative CPU/RSS bound or synthetic resource count.

## S4 — Async source provider, caching and reload (deferred)

An eventual `LiquidTemplateSource` protocol may return finite UTF-8 bytes plus opaque revision/identity. Source admission must be atomic and deterministic; filesystem access requires explicitly scoped root, symlink/path escape protection, bounded reads, extension policy and revision-aware cache invalidation. Never load from the current directory, network or user input implicitly. No source-provider/cache implementation is authorized in O0.5.

## S5 — Optional application request projections (deferred)

A later caller-supplied `@Sendable` projection may turn a **small allowlisted set** of request data (locale, public display name, etc.) into an explicit LiquidObject. No implicit Authorization/cookies/headers, request context capture or automatic session exposure. Conflicting keys need a documented reject/precedence policy. `for(_:)` remains stateless in this return.

## S6 — HTML safety and future linting (deferred)

Swift-Liquid's Shopify syntax uses explicit escaping. `View(data:)` in Vapor answers HTML; it does not sanitize all interpolated values. HTML-text escaping, attribute escaping, URL/script/style contexts and custom-filter results require distinct rules. LQ2 can eventually add source-aware advisory diagnostics; it must not silently rewrite template output in the adapter.

## S7 — Version/platform/release constraints

Vapor 5.0.0-beta.4 is a pinned beta. Swift-Liquid 1.3.1 is pinned. No automatic upgrades. The adapter's `.macOS("26.2")` declaration is not a proven minimum-runtime test; macOS 27.0 host tests do not qualify 26.2, Linux or other Apple platforms. Future beta/stable migration must recheck `ViewRenderer`, `ServiceConfiguration`, `View`, VaporTesting, traits and the complete transitive graph.

## S8 — Historic sanitizer failures

The first real-Liquid AddressSanitizer recursion test crashed and was fixed by reducing instrumented recursive frame size and bounding active delegation. Final matching-source ASan and TSan suites passed 39 tests. Keep crash/minimization fixtures as regressions; optional full Vapor sanitizer testing is separate. Do not disguise initial toolchain cache failures or disk exhaustion as product bugs.

## Recommendation for later O1.6 / O2 control tower

After O0.5 passes, decide scalar-exact partial registry policy and required prerelease scope. Only then consider `LiquidCodable`, asynchronous sources, cache, HTTP/error adapters, or a stable Vapor 5 release plan. This prevents the integration repo from reimplementing or diluting the independent Liquid core.
