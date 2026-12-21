# Changelog

All notable changes to this package are listed here. The package follows [Semantic Versioning](https://semver.org); the major version tracks the Vapor major: `1.x` for Vapor 4 (this branch, `vapor4`), `2.x` for Vapor 5 (branch `main`). While Vapor 5 is in beta, `main` releases are `2.0.0-beta.N`, and a new beta may break the API.

## Unreleased

## 1.1.0 (2026-12-21)

### Changed

- Accept Swift-JSON `"1.14.0"..<"3.0.0"` instead of 1.x only, and require Swift-Liquid `from: "4.0.2"`, the first Swift-Liquid release that admits Swift-JSON 2. The adapter now resolves together with Swift-JSON-Vapor 1.1.0 (Swift-JSON 2) as well as 1.0.0 (Swift-JSON 1.x). No API or rendering change; CI tests Swift-JSON 2 and 1.14.0.

## 1.0.0 (2026-12-20)

### Added

- `LiquidVapor` for Vapor 4, with the same API names and rendering semantics as the Vapor 5 line: `LiquidVaporRenderer`, `LiquidVaporExactRenderer`, `LiquidVaporTemplates`, `LiquidVaporExactTemplates` and `LiquidVaporContextEncoder`.
- Vapor 4 integration: both renderers implement `render(_:_:) -> EventLoopFuture<View>` and keep their `async` `render`; they take an `eventLoop` (default: NIO's shared group), and `for(_:)` binds them to the request's loop. `app.views.use(.liquid(templates))` installs the renderer for `req.view`.
- Depends on Swift-Liquid `from: "4.0.0"`, Swift-JSON `from: "1.14.0"` and Vapor `from: "4.122.4"`. Linux (x86_64, arm64) and macOS 15 or later. Resolves together with Swift-JSON-Vapor `1.x`.
- `LiquidVaporContextEncoder` is a thin layer over Swift-Liquid 4's `LiquidObject(encoding:)` ([ADR-007](Documentation/Decisions/ADR-007-CONTEXT-THROUGH-LIQUID-JSON-BRIDGE.md)): Swift-JSON `JSONCodingOptions` and a `LiquidJSONNumberPolicy`, `Int64` integers, `LiquidJSONError` on rejected values, dates as ISO 8601 text and `Data` as Base64 by default.
- `Examples/VaporServer`: a small Vapor 4 server with a layout, a partial and explicit escaping.
- Release lines: `1.x` for Vapor 4 on `vapor4`, `2.x` for Vapor 5 on `main` ([ADR-006](Documentation/Decisions/ADR-006-RELEASE-LINES-PER-VAPOR-MAJOR.md)).
