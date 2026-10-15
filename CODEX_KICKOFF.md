# Codex kickoff — Swift-Liquid-Vapor v0.1, O0/O1

## Mandate

Bootstrap the newly authorized `Swift-Liquid-Vapor` Git repository and qualify an independently released SwiftPM package offering one `LiquidVapor` library product. Native Vapor 5 beta `ViewRenderer` support must remain a thin adapter over Swift-Liquid's existing public API, not a rewrite of either engine. **No Swift-Liquid/Vapor upstream repo modification is authorized.**

Control-tower source seed is supplied, along with independently written tests and documentation. The seed is *not* represented as a verified Swift 6.4 binary; the research environment has Swift 6.2.1 only. You must reconcile every signature against the real pinned dependencies and fix it without weakening semantics.

## Source pins, intentionally exact

- Swift-Liquid `1.3.1`: `fb81cf4ff01f1bf098ceb5fff65638b1271294e0` — product `Liquid`.
- Vapor `5.0.0-beta.4`: `88754c79b3bb298e2ff2765b092691aae8c757b1` — products `Vapor`, `VaporTesting` (test only).
- Required Swift tools/compiler 6.4 and macOS 26.2+; preserve Linux only after actual qualification.
- Review Vapor source `Sources/Vapor/Application.swift:65-125`, `View/ViewRenderer.swift`, `View/View.swift`, `VaporTesting/withApp.swift` before adapting.

## O0 — Native bootstrap and correctness probe

1. Inspect checkout, Git remotes, branch cleanliness, pinned dependencies, compiler/SDK, installed Xcode, package resolution. Create a dedicated feature branch; do not merge before gates are green.
2. `swift package resolve` and `swift build -c debug` / `-c release` against the actual Swift 6.4 toolchain. Adjust package/platform/product imports only when necessary; record any differences.
3. Compile the `ViewRenderer` conformance and `VaporTesting.withApp` route fixture. Correct misleading previous Vapor-4 example patterns; preserve `Application.ServiceConfiguration(viewRenderer: .provided(...))`.
4. Run all `ContextEncodingTests`, `TemplatesTests`, `RendererTests`, `VaporIntegrationTests`. Fix any real errors at the boundary without converting failed models into partial Liquid values.
5. Check license, packages graph (only Swift-Liquid and Vapor as *direct* dependencies), pins and documentation. All tests must be real native tests, not signature-shim checks alone.

## O1 — Semantic and safety qualification

1. Audit the custom `LiquidVaporContextEncoder` against Swift `Encoder` contracts: keyed/unkeyed/single containers, nested objects/arrays, `superEncoder`, optionals, nil, duplicate scalar-exact keys, date/data/decimal rejection, `Int64/UInt64` bounds, finite `Float/Double`, custom CodingKeys, thrown nested `Encodable`, container conflict, arbitrary model code and cancellation.
2. Prove the encoding bridge returns only complete keyed `LiquidObject` values. Verify that optional `.none` remains absent while explicit `encodeNil` produces `.null`; Swift-String canonical equality is **not** used for output key identity. Warn about callers who build Swift dictionaries before encoding (possible prior Unicode key collapse).
3. Qualify the template bundle: source parsing once, named roots, normal `include`/`render` with complete partial mapping, `.liquid` suffix lookup, rejected traversal/aliases, fallback behavior, source and count budgets, nested/ambiguous key names, and malformed UTF-8 at caller ingestion.
4. Verify Liquid escaping is unchanged in Vapor HTML responses: raw `{{ value }}` does not autoescape; `| escape` does. Test HTML characters, arrays/objects, nested data and custom filter results. Use the pinned LiquidEngine as authority, not an invented HTML sanitizer.
5. Verify operational failure taxonomy: missing root, filter failures, template syntax failures, source depth/loop/output/resource errors, task cancellation, unexpected host exceptions. No recovered diagnostics are silently treated as clean successful views.
6. Run at least 16 concurrently initiated renders sharing one immutable engine and template bundle with disjoint input contexts. Output and error state must not leak across requests; `for(_:)` does not expose `Request` or headers to templates.
7. Check conversion budgets versus render budgets separately; if the product intends one cumulative operation, propose and qualify a specific accounting contract. Do not claim complete metering by merely configuring two independent finite limits.
8. Qualify no implicit filesystem/network I/O. Future loader/cache work is O2, **not this wave**.

## O1.5 — Focused API/design decisions (documents, not broad implementation)

- Determine whether `LiquidVaporContextEncoder` belongs in a generic dependency-free `LiquidCodable` product in the upstream repository long-term. Do **not** relocate it without explicit authorization.
- Review request-scoped injected safe variables and whether a deliberately explicit context builder should exist. Do not make `Request` properties globally readable.
- Assess an async `LiquidTemplateSource` + immutable prepared bundle interface, with bounded sandboxing and cache invalidation semantics. Do not implement filesystem loaders yet.
- Investigate static HTML-escaping lint warnings via LQ2's forthcoming analyzer, without changing Shopify rendering semantics.
- Evaluate Vapor 5 prerelease upgrade path and likely stable release package tagging. Keep supported platform claims evidence-backed.

## Release/return gate

Run full native debug/release tests, Swift strict concurrency, sanitizer/resource checks if feasible, lint/format/docs checks and integration route tests. Record actual command lines and exit codes. Return:

```text
Return/Swift-Liquid-Vapor-O0O1-YYYY-MM-DD/
  STATUS.md
  SOURCE_AND_LOCK.json
  API_AND_DEPENDENCIES.md
  CONFORMANCE_TESTS.md
  TOOLCHAIN_AND_COMMANDS.txt
  SEMANTIC_RISKS.md
  UPSTREAM_API_PROPOSALS.md
  NEXT_WAVE.md
  logs/
  source.patch
```

Distinguish implemented, tested, qualified and deferred. If real Vapor dependencies or numeric model limitations block certification, keep status BLOCKED/PARTIAL; do not claim full readiness.

## Concrete kickoff command

```sh
swift --version
swift package resolve
swift build -c debug
swift test -c debug
swift test -c release
python3 Scripts/verify_bootstrap.py
```

No background jobs or unbounded redesign. Deliver the maximum independently verified slice in the return package.
