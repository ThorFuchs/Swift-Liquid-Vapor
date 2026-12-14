# Changelog

All notable changes to this package are listed here. The package follows [Semantic Versioning](https://semver.org); the major version tracks the Vapor major: `2.x` for Vapor 5 (this branch, `main`), `1.x` for Vapor 4 (branch `vapor4`). While Vapor 5 is in beta, `main` releases are `2.0.0-beta.N`, and a new beta may break the API.

## Unreleased (planned as 2.0.0-beta.1)

### Added

- `LiquidVapor` library: Liquid templates as Vapor 5 views (`LiquidVaporRenderer`, `LiquidVaporExactRenderer`), immutable template bundles (`LiquidVaporTemplates`, `LiquidVaporExactTemplates`) and a checked `Encodable` context encoder (`LiquidVaporContextEncoder`).
- `Examples/VaporServer`: a small Vapor 5 server with a layout, a partial and explicit escaping.

### Changed

- Depend on Swift-Liquid `from: "3.0.0"` and Vapor `from: "5.0.0-beta.6"` instead of `exact: "2.0.0"` and a beta.4 revision. Swift-JSON-Vapor and this package now resolve together. `Package.resolved` is no longer committed.
- The adapter enables none of Vapor's optional package traits.
- Linux (x86_64, arm64) is the primary platform; macOS 27 or later is supported. CI runs on GitHub-hosted runners.
- Release lines: `2.x` for Vapor 5 on `main`, `1.x` for Vapor 4 on `vapor4` ([ADR-006](Documentation/Decisions/ADR-006-RELEASE-LINES-PER-VAPOR-MAJOR.md)).

### Removed

- Qualification evidence, return packets, control documents, scripts, the manifest and the self-hosted workflow. They remain at the tag `archive/pre-lean-2026-12`; see [ADR-005](Documentation/Decisions/ADR-005-LEAN-COMMUNITY-BASELINE.md).
