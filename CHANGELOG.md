# Changelog

All notable changes to this package are listed here. The package follows [Semantic Versioning](https://semver.org); the major version tracks the Vapor major: `1.x` for Vapor 4 (this branch, `vapor4`), `2.x` for Vapor 5 (branch `main`). While Vapor 5 is in beta, `main` releases are `2.0.0-beta.N`, and a new beta may break the API.

## Unreleased (planned as 1.0.0)

### Added

- `LiquidVapor` for Vapor 4, with the same API names and rendering semantics as the Vapor 5 line: `LiquidVaporRenderer`, `LiquidVaporExactRenderer`, `LiquidVaporTemplates`, `LiquidVaporExactTemplates` and `LiquidVaporContextEncoder`.
- Vapor 4 integration: both renderers implement `render(_:_:) -> EventLoopFuture<View>` and keep their `async` `render`; they take an `eventLoop` (default: NIO's shared group), and `for(_:)` binds them to the request's loop. `app.views.use(.liquid(templates))` installs the renderer for `req.view`.
- Depends on Swift-Liquid `from: "3.0.0"` and Vapor `from: "4.122.0"`. Linux (x86_64, arm64) and macOS 15 or later.
- `Examples/VaporServer`: a small Vapor 4 server with a layout, a partial and explicit escaping.
- Release lines: `1.x` for Vapor 4 on `vapor4`, `2.x` for Vapor 5 on `main` ([ADR-006](Documentation/Decisions/ADR-006-RELEASE-LINES-PER-VAPOR-MAJOR.md)).
