# Swift-Liquid-Vapor

**Vapor 5 integration for the dependency-free Swift-Liquid template engine.**

> **Bootstrap v1.0 · 2026-10-16.** The bundled Swift source is an implementation seed, not a verified production release. Source/type tests passed on a Swift 6.2.1 compatibility shim; native Swift 6.4/Vapor 5 build and full integration tests are **not yet executed**. See `Evidence/` and the O0 gates.

This is a **standalone Git repository and a standalone SwiftPM package**, with one library product, `LiquidVapor`. Neither Swift-Liquid nor Vapor needs to depend on this package. It brings no additional JSON library or second Liquid language implementation.

## Why a sibling repository?

The base `Swift-Liquid` supports Apple platforms with **zero external dependencies**. Vapor 5 requires a newer platform baseline, networking/HTTP infrastructure, and its own beta release cadence. Keeping the integration in a separate repository avoids expanding the core engine's dependency resolution, supported-platform matrix, security surface, and release lifecycle.

```text
Swift-Liquid                      vapor/vapor (Vapor 5 beta)
     └──────────────┬──────────────────────┘
                    ▼
          Swift-Liquid-Vapor
                 LiquidVapor
            ┌────────┴─────────┐
     Template bundle     Checked Encodable model
            └────────┬─────────┘
                     ▼
            Vapor ViewRenderer
              (async View)
```

## MVP behavior

- Conforms to Vapor 5's `ViewRenderer: Sendable` using `render(_:_: ) async throws -> View` and `for(_ request:)`.
- Uses `Application.ServiceConfiguration(viewRenderer: .provided(renderer))` **at app initialization**, not the legacy Vapor 4 `app.views.use(...)` API.
- Reuses immutable `LiquidTemplate` objects in an explicitly supplied, compiled template bundle; no filesystem, network, or automatic cache.
- Offers an isolated `LiquidVaporContextEncoder` for trusted `Encodable` application models; requires keyed roots, rejects duplicate exact keys, out-of-Int integers, nonfinite floating-point numbers, `Date`/`Data`/`Decimal` without explicit policy, and enforces finite structural limits.
- Preserves **Shopify Liquid escaping semantics**. Vapor returns `text/html`, but raw Liquid interpolation does **not** become automatically HTML-escaped. Use `| escape` for untrusted HTML-visible data.
- Makes no automatic `Request` objects/headers/cookies/session data template-accessible; developers explicitly encode desired context.
- Native Liquid engine errors, quota failures, unexpected custom filter errors, and `CancellationError` propagate. No success response on a failed render.

## Developer usage — Vapor 5

```swift
import Liquid
import LiquidVapor
import Vapor

struct Page: Encodable, Sendable {
    let title: String
}

let templates = try LiquidVaporTemplates([
    .init("home", "<h1>{{ title | escape }}</h1>")
])
let renderer = LiquidVaporRenderer(templates: templates)
let services = Application.ServiceConfiguration(
    viewRenderer: .provided(renderer)
)
let app = try Application(.development, services: services)

app.get("home") { request async throws -> View in
    try await app.viewRenderer.for(request).render(
        "home", Page(title: "Hello from Liquid")
    )
}
```

Vapor 5's `Application` is initialized with the services; the example omits application run/shutdown setup. See `Examples/MinimalVapor5.swift.example` and the `VaporIntegrationTests` test using `withApp` from VaporTesting.

## Install / qualify

Pin snapshot revisions in `Package.swift` (also recorded in `Documentation/References/UPSTREAM_LOCK.json`):

- Swift-Liquid **1.3.1**, commit `fb81cf4ff01f1bf098ceb5fff65638b1271294e0`.
- Vapor **5.0.0-beta.4**, commit `88754c79b3bb298e2ff2765b092691aae8c757b1`.
- Tools **Swift 6.4**; Vapor 5 declares a **macOS 26.2** minimum; Linux requires a separately qualified toolchain.

```sh
swift --version
swift package resolve
swift build -c debug
swift test -c debug
swift test -c release
python3 Scripts/verify_bootstrap.py
```

The control-tower container uses Swift 6.2.1 and cannot build the pinned Swift 6.4/Vapor 5 dependency graph. Never infer actual Vapor compatibility solely from `swiftc -typecheck` against shims.

## Status / roadmap

| Layer | Bootstrap status | Production gate |
|---|---|---|
| Package manifest and pins | Written | O0 native resolve |
| Vapor 5 `ViewRenderer` adaptation | Implemented as source | O0 native protocol conformance |
| Immutable named templates | Implemented as source | O1 exact alias, source, partial tests |
| Checked `Encodable` bridge | Implemented as source | O1 nested, overflow, security tests |
| Request-scope isolation | Designed (`for` returns immutable self) | O1 concurrent route tests |
| Async loaders and shared caches | Not implemented | O2 optional design |
| Application shortcuts / stable Vapor releases | Not implemented | Release qualification |
| HTTP streaming output | Not implemented | Separate performance lane |

**Start Codex with `AGENTS.md` and `CODEX_KICKOFF.md`.** They define the exact first implementation gates and the return package expected by the control tower.

## Contents

- `Sources/LiquidVapor`: initial typed encoder, compiled template bundle and Vapor renderer.
- `Tests/LiquidVaporTests`: Swift Testing contracts, including VaporTesting end-to-end route fixture.
- `Documentation/Architecture`: semantic constitution, source/storage, encoding, async/rendering, security, limits.
- `Documentation/Decisions`: ADRs and rejected coupling decisions.
- `Documentation/Qualification`: acceptance matrix, executable gates, return schema.
- `Documentation/References`: upstream pins and source-API references.
- `Examples`: reference application snippet.
- `Scripts`: packet integrity and static dependency audit.
- `Evidence`: checks actually executed in the control-tower environment (not fabricated native qualification).

## License

Apache-2.0 for the new original scaffold, subject to the maintainer's final approval prior to publication. Upstreams are third-party packages fetched through SwiftPM; no Swift-Liquid or Vapor source is copied into this starter. See `NOTICE` and `THIRD_PARTY_NOTICES.md`.
