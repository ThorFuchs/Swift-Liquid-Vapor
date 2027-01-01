<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="Documentation/Identity/dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="Documentation/Identity/light.svg">
    <img alt="Swift Liquid Vapor" src="Documentation/Identity/light.png" width="100%">
  </picture>
</h1>

**Liquid templates as Vapor 5 views, built on [Swift-Liquid](https://github.com/ThorFuchs/Swift-Liquid).**

[![CI](https://github.com/ThorFuchs/Swift-Liquid-Vapor/actions/workflows/ci.yml/badge.svg)](https://github.com/ThorFuchs/Swift-Liquid-Vapor/actions/workflows/ci.yml)
[![Documentation](https://github.com/ThorFuchs/Swift-Liquid-Vapor/actions/workflows/website.yml/badge.svg?branch=main)](https://thorfuchs.github.io/Swift-Liquid-Vapor/)
[![Swift 6.4](https://img.shields.io/badge/Swift-6.4-F05138.svg)](https://www.swift.org)
[![Platforms: Linux | macOS](https://img.shields.io/badge/platforms-Linux%20%7C%20macOS-lightgrey.svg)](#requirements)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

`LiquidVapor` is a Vapor `ViewRenderer` for Shopify Liquid templates. It is an opt-in companion for Vapor applications that want Liquid templates; it does not replace Leaf or change Vapor's defaults.

> **Status:** `2.0.0-beta.1`, tracking Vapor 5's beta. For Vapor 4, see the [`vapor4` branch](https://github.com/ThorFuchs/Swift-Liquid-Vapor/tree/vapor4) (`1.x`). CI tests on Linux (x86_64, arm64) and builds on macOS with Swift 6.4, Swift-Liquid 4.0.2 or later and Vapor 5.0.0-beta.7, on Swift-JSON 2.x and 1.14.0.

[Website](https://thorfuchs.github.io/Swift-Liquid-Vapor/) · [Documentation](https://thorfuchs.github.io/Swift-Liquid-Vapor/LiquidVapor/documentation/liquidvapor/) · [Example server](Examples/VaporServer) · [Changelog](CHANGELOG.md) · [Hummingbird sibling](https://github.com/ThorFuchs/Swift-Liquid-Hummingbird)

## Requirements

| | |
|---|---|
| Swift | 6.4, Swift 6 language mode |
| Linux | Primary platform (x86_64, arm64) |
| macOS | 27 or later (Vapor 5's own minimum) |
| Swift-Liquid | 4.0.2 or later 4.x |
| Swift-JSON | 1.14.0 or later, up to 2.x; both majors are tested |
| Vapor | 5.0.0-beta.7 or later 5.x |

iOS, tvOS, watchOS, visionOS and WebAssembly are out of scope: this is a server package. The adapter enables none of Vapor's optional package traits; your application's own Vapor dependency decides which ones are on. Together with [Swift-JSON-Vapor](https://github.com/ThorFuchs/Swift-JSON-Vapor), both packages must resolve to the same Swift-JSON major. This adapter and Swift-Liquid 4.0.2 accept Swift-JSON 1.x and 2.x, so it combines with Swift-JSON-Vapor 2.0.0-beta.3 (Swift-JSON 2) as well as with releases on Swift-JSON 1.x.

## Installation

```swift
.package(url: "https://github.com/ThorFuchs/Swift-Liquid-Vapor.git", from: "2.0.0-beta.1"),   // Vapor 5
.package(url: "https://github.com/ThorFuchs/Swift-Liquid-Vapor.git", from: "1.1.0"),          // Vapor 4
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
let renderer = LiquidVaporRenderer(templates: templates)
let app = try Application(services: .init(viewRenderer: .provided(renderer)))

app.get("home") { request async throws -> View in
    try await app.viewRenderer.for(request).render("home", Page(title: "Hello from Liquid"))
}
```

Vapor 5 selects the view renderer when the application is created. Templates are parsed once into an immutable bundle; the same bundle serves `include` and `render` partials. The adapter never reads files or the network: your application supplies the template sources, for example read from disk at startup.

## Context and escaping

- `LiquidVaporContextEncoder` turns an `Encodable` model into a Liquid context with Swift-Liquid's JSON bridge (`LiquidObject(encoding:)`, [ADR-007](Documentation/Decisions/ADR-007-CONTEXT-THROUGH-LIQUID-JSON-BRIDGE.md)). The model must encode as an object. Integers must fit `Int64` and non-finite numbers are errors (a Liquid JSON conversion failure with the value's JSON Pointer), not silent conversions. Dates become ISO 8601 text that Liquid's `date` filter reads, `Data` becomes Base64. Pass your own Swift-JSON `JSONCodingOptions` (limits, date and data strategy) or number policy to change that: `LiquidVaporRenderer(templates: templates, encoder: .init(options: options))`.
- Applications that already build a `LiquidObject` call `renderLiquid(_:context:)`.
- Request data, headers, cookies and session data never reach a template unless you encode them.
- Liquid output is **not** HTML-escaped automatically, even though Vapor answers `text/html`. Use `| escape` for every value that is not trusted HTML.
- Liquid errors, adapter errors and cancellation propagate unchanged. A failed render never produces a partial view.

## Exact templates

`LiquidVaporExactTemplates` and `LiquidVaporExactRenderer` keep template names' exact UTF-8 spelling in a `LiquidTemplateRegistry`. Use `.standard` for ordinary `Encodable` or `LiquidObject` rendering, or select `.closedSystemV1` and call `renderRich(_:environment:)` with a `LiquidSystemEnvironment`. A profile mismatch throws `LiquidVaporExactError`.

Template names are not an authorization boundary. The ordinary bundle rejects ambiguous declarations, but its lookups use Swift `String` identity, so canonically equivalent names (for example `K` and the Kelvin sign) select the same template. Choose templates only from trusted values; see [ADR-004](Documentation/Decisions/ADR-004-PARTIAL-NAME-RELEASE-POLICY.md).

## Example

[`Examples/VaporServer`](Examples/VaporServer) is a small Vapor 5 server with a layout, a partial and explicit escaping. Run it from its directory:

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

See [CONTRIBUTING.md](CONTRIBUTING.md). Questions and help: [SUPPORT.md](SUPPORT.md). Report vulnerabilities privately as described in [SECURITY.md](SECURITY.md). Everyone taking part follows the [code of conduct](CODE_OF_CONDUCT.md).

The earlier qualification records (O0–R4 evidence, return packets, control documents, scripts) were removed from `main`. They remain available at the tag `archive/pre-lean-2026-12`.

## License

Apache-2.0. See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
