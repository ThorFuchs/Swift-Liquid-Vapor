# Swift-Liquid-Vapor

**Liquid templates as Vapor 4 views, built on [Swift-Liquid](https://github.com/ThorFuchs/Swift-Liquid).**

[![CI](https://github.com/ThorFuchs/Swift-Liquid-Vapor/actions/workflows/ci.yml/badge.svg)](https://github.com/ThorFuchs/Swift-Liquid-Vapor/actions/workflows/ci.yml)
[![Swift 6.4](https://img.shields.io/badge/Swift-6.4-F05138.svg)](https://www.swift.org)
[![Platforms: Linux | macOS](https://img.shields.io/badge/platforms-Linux%20%7C%20macOS-lightgrey.svg)](#requirements)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

`LiquidVapor` is a Vapor `ViewRenderer` for Shopify Liquid templates. It is an opt-in companion for Vapor applications that want Liquid templates; it does not replace Leaf or change Vapor's defaults.

> **Status:** pre-release of the Vapor 4 line (`1.x`, branch `vapor4`). No version has been tagged yet; the first release will be `1.0.0`. For Vapor 5, use [`main`](https://github.com/ThorFuchs/Swift-Liquid-Vapor) (`2.x`). CI tests on Linux (x86_64, arm64) and builds on macOS with Swift 6.4, Swift-Liquid 3.0.0 or later and Vapor 4.122 or later. Whether this line moves to Swift-Liquid 4.0 is decided at that release ([ADR-006](Documentation/Decisions/ADR-006-RELEASE-LINES-PER-VAPOR-MAJOR.md)).

## Requirements

| | |
|---|---|
| Swift | 6.4, Swift 6 language mode |
| Linux | Primary platform (x86_64, arm64) |
| macOS | 15 or later |
| Swift-Liquid | 3.0.0 or later 3.x |
| Vapor | 4.122 or later 4.x |

iOS, tvOS, watchOS, visionOS and WebAssembly are out of scope: this is a server package. It resolves together with the `1.x` line of [Swift-JSON-Vapor](https://github.com/ThorFuchs/Swift-JSON-Vapor).

## Installation

Until `1.0.0` is tagged, depend on the `vapor4` branch:

```swift
.package(url: "https://github.com/ThorFuchs/Swift-Liquid-Vapor.git", branch: "vapor4"),
```

After the first release:

```swift
.package(url: "https://github.com/ThorFuchs/Swift-Liquid-Vapor.git", from: "2.0.0-beta.1"),   // Vapor 5
.package(url: "https://github.com/ThorFuchs/Swift-Liquid-Vapor.git", from: "1.0.0"),          // Vapor 4
```

Then add the product to your target:

```swift
.product(name: "LiquidVapor", package: "Swift-Liquid-Vapor"),
```

## Render Liquid views

```swift
import LiquidVapor
import Vapor

struct Page: Encodable, Sendable {
    let title: String
}

let templates = try LiquidVaporTemplates([
    .init("home", "<h1>{{ title | escape }}</h1>")
])
// In configure(_:):
app.views.use(.liquid(templates))

app.get("home") { request async throws -> View in
    try await request.view.render("home", Page(title: "Hello from Liquid"))
}
```

`req.view` returns the renderer bound to the request's event loop; `LiquidVaporRenderer` also offers an `async` `render` directly. To pass a custom `LiquidEngine` or encoder, use `.liquid(templates, engine:encoder:)`, or install a renderer yourself with `app.views.use { app in LiquidVaporRenderer(templates: templates, eventLoop: app.eventLoopGroup.next()) }`. Templates are parsed once into an immutable bundle; the same bundle serves `include` and `render` partials. The adapter never reads files or the network: your application supplies the template sources, for example read from disk at startup.

## Context and escaping

- `LiquidVaporContextEncoder` turns an `Encodable` model into a Liquid context. The root must be keyed. Duplicate keys, integers outside `Int`, non-finite numbers and `Date`, `Data` or `Decimal` without an explicit strategy are errors, not silent conversions. Model size and depth are bounded.
- Applications that already build a `LiquidObject` call `renderLiquid(_:context:)`.
- Request data, headers, cookies and session data never reach a template unless you encode them.
- Liquid output is **not** HTML-escaped automatically, even though Vapor answers `text/html`. Use `| escape` for every value that is not trusted HTML.
- Liquid errors, adapter errors and cancellation propagate unchanged. A failed render never produces a partial view.

## Exact templates

`LiquidVaporExactTemplates` and `LiquidVaporExactRenderer` keep template names' exact UTF-8 spelling in a `LiquidTemplateRegistry`. Use `.standard` for ordinary `Encodable` or `LiquidObject` rendering, or select `.closedSystemV1` and call `renderRich(_:environment:)` with a `LiquidSystemEnvironment`. A profile mismatch throws `LiquidVaporExactError`.

Template names are not an authorization boundary. The ordinary bundle rejects ambiguous declarations, but its lookups use Swift `String` identity, so canonically equivalent names (for example `K` and the Kelvin sign) select the same template. Choose templates only from trusted values; see [ADR-004](Documentation/Decisions/ADR-004-PARTIAL-NAME-RELEASE-POLICY.md).

## Example

[`Examples/VaporServer`](Examples/VaporServer) is a small Vapor 4 server with a layout, a partial and explicit escaping. Run it from its directory:

```sh
cd Examples/VaporServer
swift run LiquidVaporExample          # listens on 127.0.0.1:8080, set LIQUIDVAPOR_PORT to change
curl localhost:8080/products
```

## Versioning

The package follows [Semantic Versioning](https://semver.org), and its major version tracks the Vapor major, as in Swift-JSON-Vapor:

| Adapter | Vapor | Branch | Platforms |
|---|---|---|---|
| 2.x | 5 | `main` | Linux, macOS 27+ |
| 1.x | 4 | `vapor4` | Linux, macOS 15+ |

While Vapor 5 is in beta, `main` releases `2.0.0-beta.N`, and a new beta may break the API. `2.0.0` follows Vapor 5.0.0's final release. Changes are listed in [CHANGELOG.md](CHANGELOG.md); decisions in [`Documentation/Decisions`](Documentation/Decisions).

## Development

```sh
swift build
swift test
```

See [CONTRIBUTING.md](CONTRIBUTING.md). Report vulnerabilities privately as described in [SECURITY.md](SECURITY.md).

The earlier qualification records (O0–R4 evidence, return packets, control documents, scripts) were removed from `main`. They remain available at the tag `archive/pre-lean-2026-12`.

## License

Apache-2.0. See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
