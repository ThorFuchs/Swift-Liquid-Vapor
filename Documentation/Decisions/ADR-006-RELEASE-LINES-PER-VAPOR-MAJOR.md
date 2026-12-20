# ADR-006 — One release line per Vapor major

- **Status:** accepted by the maintainer on 2026-12-14 (asked to mirror Swift-JSON-Vapor ADR 0003).

## Context

Vapor 4 is the stable, widely deployed version; Vapor 5 is in beta. Swift-JSON-Vapor already ships one line per Vapor major. One SwiftPM package cannot depend on two Vapor majors, and a repository exposes only its root package to URL dependencies. The Vapor-specific part of this adapter is small (the two renderers, about 110 lines); the template bundles and the context encoder do not depend on Vapor.

## Decision

1. One repository, two branches: `main` targets Vapor 5, `vapor4` targets Vapor 4.
2. The adapter's major version tracks the Vapor major, as in Swift-JSON-Vapor: `1.x` for Vapor 4, `2.x` for Vapor 5. While Vapor 5 is in beta, `main` releases `2.0.0-beta.N`; `2.0.0` follows Vapor 5.0.0 final.
3. Both lines keep the same public API names (`LiquidVaporRenderer`, `LiquidVaporExactRenderer`, `LiquidVaporTemplates`, `LiquidVaporExactTemplates`, `LiquidVaporContextEncoder`, `LiquidVaporError`, `LiquidVaporExactError`) and the same rendering semantics. Differences follow Vapor's own API: in Vapor 4, `ViewRenderer.render` returns an `EventLoopFuture<View>` and the renderer is installed with `app.views.use { _ in renderer }`.
4. Platform floors follow the stricter of Swift-Liquid and the Vapor major: Linux and macOS 15 for `1.x`, Linux and macOS 27 for `2.x`.
5. Fixes land on `main` first and are ported to `vapor4`. Each branch runs its own CI.

## Consequences

- Applications pick the line with their Vapor version, `from: "1.0.0"` or `from: "2.0.0-beta.1"`, as with Swift-JSON-Vapor.
- The small Vapor-specific code exists twice. When Vapor 4 reaches end of life, `vapor4` stops receiving fixes.
- The move to Swift-Liquid 4.0 changes how contexts are built. On `main` it lands within the `2.0.0-beta.N` series; on `vapor4` it needs a new major or stays out of `1.x`, decided when Swift-Liquid 4.0 is released. Decided at that release (2026-12-20): neither line had a tag yet, so both start on Swift-Liquid 4.0 (`2.0.0-beta.1` and `1.0.0`) with the same context encoder ([ADR-007](ADR-007-CONTEXT-THROUGH-LIQUID-JSON-BRIDGE.md)).
