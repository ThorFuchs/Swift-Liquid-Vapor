# Native qualification — 2026-10-16

**PARTIAL. O0/O1 release certification is blocked.** No merge, publication or tag
was performed. The new repository has a preserved seed commit and a dedicated
`codex/o0-o1-native-qualification` branch; no remote was supplied or configured.

The host has Apple Swift 6.4, Xcode 27.2 (27B5019j), macOS 27.0 arm64. The package
deployment floor remains macOS 26.2. Native builds of the isolated core lane use
the real Swift-Liquid 1.3.1 commit, not compatibility modules. The dated return
packet records final per-command results and source hashes.

The full graph stalled during resolution/graph processing. Exact revisions,
a candidate transitive lockfile, exact-tag diagnostics at the same commits, and
the alternate native build backend did not complete the recorded bounded
attempts. A debug attempt reached its 240-second timeout; release and full test
attempts reached 60-second timeouts before compilation. Earlier resolver
attempts were explicitly interrupted. These are observed timeouts, not proof
that the dependency requirements are unsatisfiable or of a particular SwiftPM bug.

`Package.resolved` contains a **candidate** graph whose 31 checkouts were
materialized. It has not completed SwiftPM graph validation. The two direct
revisions and release tags were checked against the actual fetched repositories.
Both upstream working trees remain clean. See `Evidence/Native-2026-10-16/`.

Implemented corrections include terminal encoding failures, direct mutable
container storage, exact UTF-8 duplicate indexing, checked Int128/UInt128,
bounded active delegation and depth configuration, strict UTF-8 byte ingestion,
finite template-name lengths, and cancellation after final output allocation.
Date/Data/Decimal defaults and Liquid output semantics remain unchanged.

The final native core Debug and Release lanes each passed 39 tests in five suites (exit 0); Release used complete strict concurrency and warnings as errors. Logs include matching final source SHA-256 snapshots.

The isolated core suite exercises the encoder, immutable bundle and actual
Liquid composition. It excludes LiquidVaporRenderer and Vapor entirely. Its
success cannot certify ViewRenderer conformance, Application initialization,
VaporTesting.withApp, HTTP response bytes or request isolation. Those fixtures
are written and source-reviewed but remain unqualified.

The initial AddressSanitizer recursion crash was reproduced and fixed by keeping the large scalar-cast frame outside recursive delegation. Final full AddressSanitizer and ThreadSanitizer core lanes each passed all 39 tests (exit 0) on the final source snapshot. The initial ThreadSanitizer attempt hit disk exhaustion; its incomplete evidence is retained separately.
One terminal JSON record could not be written when the disk filled; its unknown
exit status is labeled honestly. Logical quotas are tested; peak RSS, one shared
conversion/render ledger, Linux, the macOS 26.2 runtime floor and remote CI remain
unqualified.

Source inspection confirms the pinned Vapor initializer/protocol/View/testing
APIs. It does not substitute for their native compiler witnesses. The next wave
should isolate the package graph stall, finish full native debug/release and
HTTP qualification, and resolve the documented sanitizer/resource limitations.
