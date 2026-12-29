# Changelog

All notable changes to this package are listed here. The package follows [Semantic Versioning](https://semver.org); the major version tracks the Vapor major: `2.x` for Vapor 5 (this branch, `main`), `1.x` for Vapor 4 (branch `vapor4`). While Vapor 5 is in beta, `main` releases are `2.0.0-beta.N`, and a new beta may break the API.

## Unreleased

- Source of a website with a start page and the API reference, and a first guide in the documentation.
- README: banner.
- Issue forms, pull request template, support and conduct documents.
- README: the Vapor 4 line installs from `1.1.0`.

## 2.0.0-beta.1 (2026-12-21)

### Added

- `LiquidVapor` library: Liquid templates as Vapor 5 views (`LiquidVaporRenderer`, `LiquidVaporExactRenderer`), immutable template bundles (`LiquidVaporTemplates`, `LiquidVaporExactTemplates`) and an `Encodable` context encoder (`LiquidVaporContextEncoder`).
- `Examples/VaporServer`: a small Vapor 5 server with a layout, a partial and explicit escaping.

### Changed

- Depend on Swift-Liquid `from: "4.0.2"`, Swift-JSON `"1.14.0"..<"3.0.0"` and Vapor `from: "5.0.0-beta.7"` instead of `exact: "2.0.0"` and a beta.4 revision. `Package.resolved` is no longer committed. The adapter builds and passes its tests on Swift-JSON 1.x and 2.x. Swift-Liquid 4.0.2 is the first release that admits both, so the package resolves next to Swift-JSON-Vapor on either major; CI tests Swift-JSON 2 and 1.14.0.
- `LiquidVaporContextEncoder` is a thin layer over Swift-Liquid 4's `LiquidObject(encoding:)` ([ADR-007](Documentation/Decisions/ADR-007-CONTEXT-THROUGH-LIQUID-JSON-BRIDGE.md), supersedes ADR-002). It takes Swift-JSON `JSONCodingOptions` and a `LiquidJSONNumberPolicy` instead of its own `Limits`. Liquid integers are `Int64`. Encoding failures are `LiquidJSONError` or the model's own error. Dates become ISO 8601 text and `Data` becomes Base64 by default instead of being rejected.
- The adapter enables none of Vapor's optional package traits.
- Linux (x86_64, arm64) is the primary platform; macOS 27 or later is supported. CI runs on GitHub-hosted runners.
- Release lines: `2.x` for Vapor 5 on `main`, `1.x` for Vapor 4 on `vapor4` ([ADR-006](Documentation/Decisions/ADR-006-RELEASE-LINES-PER-VAPOR-MAJOR.md)).

### Removed

- The adapter's own 450-line `Encoder`, `LiquidVaporContextEncoder.Limits` and the model-related `LiquidVaporError` cases (`invalidEncodingConfiguration`, `modelNotKeyed`, `invalidContainer`, `duplicateModelKey`, `unsupportedModelType`, `modelNumberOutOfRange`, `nonfiniteModelNumber`, `modelValueCapacityExceeded`, `modelDepthExceeded`, `modelStringCapacityExceeded`, `modelEncodedNothing`).
- Qualification evidence, return packets, control documents, scripts, the manifest and the self-hosted workflow. They remain at the tag `archive/pre-lean-2026-12`; see [ADR-005](Documentation/Decisions/ADR-005-LEAN-COMMUNITY-BASELINE.md).
