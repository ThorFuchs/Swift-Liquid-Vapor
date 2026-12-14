# ADR-005 — Lean community baseline

- **Status:** accepted by the maintainer on 2026-12-13 (rebuild order for the Vapor adapters), applied 2026-12-14.
- **Replaces:** the O0–R4 qualification process, the exact-pin policy and the self-hosted CI (see tag `archive/pre-lean-2026-12`).

## Context

The adapter is about 800 lines of code, but `main` carried about 25 MB of evidence, return packets, control documents and qualification scripts. It pinned Swift-Liquid `exact: "2.0.0"` and Vapor 5.0.0-beta.4 by revision. Vapor has since reached 5.0.0-beta.6 and Swift-Liquid 3.0.0; [Swift-JSON-Vapor](https://github.com/ThorFuchs/Swift-JSON-Vapor) already moved to beta.6 with version ranges, so the two adapters could not be resolved together in one application.

The package is a contribution to the Swift on Server community: Vapor users can opt in to Liquid templates. It is an option next to Leaf, not a replacement.

## Decision

1. `main` keeps only the package, its tests, one example and short documentation. Earlier records stay at the tag `archive/pre-lean-2026-12`.
2. Dependencies use version ranges: Swift-Liquid `from: "3.0.0"`, Vapor `from: "5.0.0-beta.6"` with none of Vapor's optional traits.
3. Linux (x86_64 and arm64) is the primary platform. macOS is supported at Vapor 5's minimum (macOS 27). iOS and WebAssembly are out of scope.
4. Evidence is CI on GitHub-hosted runners plus `swift test`; no separate evidence formats, manifests or return packets.
5. The public API is unchanged by this step. The move to Swift-Liquid 4.0 (Swift-JSON template contexts) follows as its own change after that release.

## Consequences

- Swift-JSON-Vapor and Swift-Liquid-Vapor resolve together on Vapor 5.0.0-beta.6 or later.
- The package can be tagged as soon as CI is green and the maintainer approves.
- Historical qualification results do not qualify the new dependency graph; the new CI does.
