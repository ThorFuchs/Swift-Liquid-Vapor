# Swift-Liquid 2.0 integration — 14 November 2026

**Status: LOCAL NATIVE QUALIFICATION / PUBLIC RELEASE HOLD.** This integration selects
Swift-Liquid 2.0.0, commit `390016a96a64a558bdc7844a0a456bf601156307`, tree
`6c78358181e62aced96109870e2f09b11ed1be01`, and retains Vapor
`88754c79b3bb298e2ff2765b092691aae8c757b1` (5.0.0-beta.4). The preceding
`902ecad` adapter receipts and source remain historical; the tests below use
the released source and the generated current graph.

The staged SwiftPM resolve used actual remote URLs and a task-local cache. It
produced 31 pins, with only Liquid changed from the prior adapter lock. This
cached resolution is not a cold external-consumer qualification. The original
and generated locks and command logs are retained privately under
`Return/Liquid2-Integration-2026-11-14/`.

The source-matched 31-pin adapter graph passed **74 tests** in each of Debug,
Release and full Address Sanitizer, including the real TCP suite and 16
concurrent requests. ASan runtime linkage was checked. New regressions cover
ordinary dynamic versus exact literal-first include, the render-subtree
restriction, a fixed clock, and retention of a selected rich value over TCP.
The original standalone public consumer, including an exhaustive switch over
the pre-existing adapter error enum, built and ran against the same complete
pins. It used separate scratch and cache with a seeded, forced lock and no
Liquid URL mirror; it was not a cold independent resolution.

A separate, locally staged **33-pin combined graph** using Content,
JSON-Vapor, Liquid-Vapor and the released Liquid 2.0.0 passed **75 tests** in
each of Debug, Release and full ASan, including a real TCP application serving
both JSON and rich Liquid routes. Its Content input was a hash-inventoried
working-tree snapshot with uncommitted changes; the test used the public
`ContentExposureLimits` configuration, not a Content-issued generation,
exposure or pin. Several transitive selections differ from the three owner
locks. The generated combined lock, exact source inventory, comparison, logs
and original failures are private evidence under the return directory; they
are not an adopted owner graph or end-to-end Content qualification.

The Liquid owner reports exact-release hosted native, safety, reference,
platform compilation, documentation, installation and archive lanes passing.
The independent corpus's **raw verdict remains failed**: the separately
reviewed profile reports 4,682 matches, five reviewed reference conflicts,
zero unexpected failures and 425 variants not executed. Those five and the
excluded variants are not passes. Liquid's release records a performance
waiver; this is not performance qualification for this adapter.

Swift-Liquid 2.0 evaluates dynamic include names first in this adapter's ordinary
parsed-template dictionary and its source-dictionary APIs; only the latter parse
selected partials lazily. This adapter's explicit rich path retains the exact
registry's literal-first lookup. Original host
inputs remain visible to isolated `render` partials, caller-local values do not,
and `include` within a `render` subtree is rejected. Tests must establish the
adapter behavior rather than transfer core qualification to the Vapor graph.

Content's owner reports its public plan-bound session, accepted generation,
pinned reader and prepared exposure remain unfinished. No Content end-to-end
acceptance, full Vapor TSan, minimum macOS runtime, remote adapter CI, or
publication decision is implied by the upstream release. Default Vapor error
handling still requires a reviewed host policy.

The separate GitHub-hosted qualification workflow is designed to run on pull
requests and main using ephemeral Apple Silicon runners. It checks the full
root graph and runs Debug, Release, Address Sanitizer and Thread Sanitizer
as independent forced-lock profiles. A separate cold-resolution profile
records all generated pin differences, checks the exact direct source identities
and revisions, and runs the full Debug suite against the generated graph. The
generated lock is kept as evidence, not adopted as the reviewed lock. A cold
Debug pass does not establish Release, sanitizer, or future-graph qualification. The
protected-main-only R2 persistent-runner workflow keeps its opt-in and reviewed
toolchain policy; its runner-local paths are set only after runner assignment.
An actual hosted result requires the corresponding run and source receipts;
the workflow's presence alone is not qualification or release acceptance.
