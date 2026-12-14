# Swift-Liquid-Vapor

**Liquid templates as Vapor 5 views, built on [Swift-Liquid](https://github.com/ThorFuchs/Swift-Liquid).**

[![Hosted qualification](https://github.com/ThorFuchs/Swift-Liquid-Vapor/actions/workflows/hosted-qualification.yml/badge.svg)](https://github.com/ThorFuchs/Swift-Liquid-Vapor/actions/workflows/hosted-qualification.yml)
[![Swift 6.4](https://img.shields.io/badge/Swift-6.4-F05138.svg)](https://www.swift.org)
[![Platforms: Linux | macOS](https://img.shields.io/badge/platforms-Linux%20%7C%20macOS-lightgrey.svg)](#requirements)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

`LiquidVapor` is a Vapor 5 `ViewRenderer` for Shopify Liquid templates. It is an opt-in
companion for Vapor applications that want Liquid templates; it does not replace Leaf or
change Vapor's defaults.

> **Status: being rebuilt, no release.** The code on `main` targets Swift-Liquid 2.0.0 and
> a pinned Vapor 5 beta. It is being rebuilt on Swift-Liquid 4.0, whose template contexts
> are [Swift-JSON](https://github.com/ThorFuchs/Swift-JSON) values, together with
> [Swift-JSON-Vapor](https://github.com/ThorFuchs/Swift-JSON-Vapor). Do not depend on it
> in production yet.

This is a separate package so that neither Swift-Liquid nor Vapor depends on it: Vapor,
SwiftNIO and their platform floor stay out of Swift-Liquid's dependency graph.

## What it does

- Conforms to Vapor 5's `ViewRenderer: Sendable` using `render(_:_: ) async throws -> View` and `for(_ request:)`.
- Uses `Application.ServiceConfiguration(viewRenderer: .provided(renderer))` **at app initialization**, not the legacy Vapor 4 `app.views.use(...)` API.
- Reuses immutable `LiquidTemplate` objects in an explicitly supplied, compiled template bundle; no filesystem, network, or automatic cache.
- Offers an isolated `LiquidVaporContextEncoder` for trusted `Encodable` application models; requires keyed roots, rejects duplicate exact keys, out-of-Int integers, nonfinite floating-point numbers, `Date`/`Data`/`Decimal` without explicit policy, and enforces finite structural limits.
- Preserves **Shopify Liquid escaping semantics**. Vapor returns `text/html`, but raw Liquid interpolation does **not** become automatically HTML-escaped. Use `| escape` for untrusted HTML-visible data.
- Makes no automatic `Request` objects/headers/cookies/session data template-accessible; developers explicitly encode desired context.
- Native Liquid engine errors, quota failures, unexpected custom filter errors, and `CancellationError` propagate. No success response on a failed render.

Template declarations reject ambiguous names, but runtime root/include/render
lookups use canonical-equivalent Swift String dictionary identity. ASCII names
alone do not prevent non-ASCII aliases such as Kelvin sign and K. Use trusted
templates and trusted selection values; do not authorize arbitrary template
selection through this lookup API. The public policy choice remains deferred in
[ADR-004](Documentation/Decisions/ADR-004-PARTIAL-NAME-RELEASE-POLICY.md).

**Render-scope migration:** Swift-Liquid 2.0 makes original host
inputs visible inside `{% render %}` partials. Caller-local assignments remain
isolated, and explicit partial bindings remain available. The earlier Liquid
1.3.1 baseline hid those host inputs. Treat every reachable template as able to
read the host values supplied for that render; do not use partial scope as an
authorization boundary. The adapter does not automatically add request data.
Liquid 2.0 also rejects an `include` executed inside a `render` subtree.

Liquid 2.0 evaluates dynamic include names first in this adapter's ordinary
parsed-template dictionary. Its source-dictionary APIs also parse selected
partials lazily; this adapter's ordinary bundle remains eagerly parsed. The
explicit exact registry retains literal-first include lookup. Neither adapter
route implicitly installs the source-dictionary resolver or performs template I/O.

## Usage with Vapor 5

```swift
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

### Exact templates

For the additive `LiquidVaporExactTemplates` and `LiquidVaporExactRenderer`,
use `.standard` for ordinary Encodable/`LiquidObject` rendering, or explicitly
select `.closedSystemV1` and call `renderRich(_:environment:)` with an admitted
`LiquidSystemEnvironment`. This generic core environment does not certify Content
issuance, trusted HTML placement or response-owner lifetime. It is not an
automatic request projection and is not a replacement for host error policy.
An unavailable system property throws; a failed render never returns a partial
successful view. A profile mismatch throws `LiquidVaporExactError` without
adding a case to the existing `LiquidVaporError` enum. Exact identity is not a
template authorization policy.

## Requirements

| Requirement | Supported |
|---|---|
| Swift | 6.4, Swift 6 language mode |
| Linux | x86_64; the full test profiles run in CI in the `swift:6.4.2-noble` container |
| macOS | 26.2 and later (Vapor 5's minimum); built in CI |
| iOS, WebAssembly | not supported (Vapor is server-only) |
| Dependencies | Swift-Liquid `exact: "2.0.0"` and Vapor 5 at revision `88754c7` (5.0.0-beta.4) until the 4.0 rebuild; see [Package.swift](Package.swift) |

## Qualification history

The package was developed against explicit qualification gates. Their records stay in the
repository as history; they describe earlier dependency graphs, not a release:

- [Liquid 2.0 integration](Documentation/Qualification/Liquid2-2026-11-14/STATUS.md): 74 tests each in Debug, Release and ASan
- [R3 host composition](Documentation/Qualification/R3/STATUS.md), [R2 release policy](Documentation/Qualification/R2/STATUS.md), [R1 baseline](Documentation/Qualification/R1/STATUS.md)
- [Development host policy example](Development/R2-HostPolicy/README.md): a reviewed middleware stack for error and logging disclosure
- [Content Collections interface](Documentation/Interfaces/ContentCollections/2026-10-29/END-TO-END-COORDINATION.md)

Default Vapor error responses and logging need a host policy before public deployment; the
adapter does not install middleware.

## Contents

- `Sources/LiquidVapor`: typed encoder, compiled template bundle and Vapor renderer.
- `Tests/LiquidVaporTests`: Swift Testing contracts, including VaporTesting end-to-end route fixture.
- `Documentation/Architecture`: semantic constitution, source/storage, encoding, async/rendering, security, limits.
- `Documentation/Decisions`: ADRs and rejected coupling decisions.
- `Documentation/Qualification`: acceptance matrix, executable gates, return schema.
- `Documentation/References`: upstream pins and source-API references.
- `Examples`: reference application snippet.
- `Scripts`: packet integrity and static dependency audit.
- `Evidence`: executed native O0.5 receipts and separately labeled historical evidence.

## License

Apache-2.0. Upstreams are third-party packages fetched through SwiftPM; no Swift-Liquid or Vapor source is copied into this package. See `NOTICE` and `THIRD_PARTY_NOTICES.md`.
