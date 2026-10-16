# O0.5 native qualification — 2026-10-16

**Local engineering qualification PASS; maintainer acceptance and publication remain separate.**

Baseline `c594cd30527bb725a31662144df5efcf0e4aaea5` is preserved. Exact delivered
source commit, parent, branch and changed files are in the packet's
SOURCE_AND_LOCK.json; source.patch is against that baseline and source.git.bundle
preserves history. No adapter merge, release tag, remote push or public release.

| Gate | Result | Evidence |
|---|---|---|
| G0 | PASS, with recorded host-exclusivity limits | Matched Xcode compiler/SDK; independent writable paths; frozen tags; unchanged accepted core snapshots |
| G1 | PASS with documented tool selection | Normal original-manifest resolve without candidate; genuine generated lock; 31 checkout audit; real native compilation |
| G2 | PASS | Full Debug and Release builds, 57/57 tests in 9 suites in both modes, real protocol witness, public consumer and live HTTP |
| G3 | PASS within stated scope | Raw/escaped bytes, terminal errors/cancellation, separate limits, unchanged core; alias release decision explicitly DEFERRED |
| G4 | PASS at delivery | Source, bundle, diff, locks, fixtures, full logs and checksums; archive CRC/manifest/bundle verification receipt accompanies ZIP |

| Native lane | Exit | Seconds | Result |
|---|---:|---:|---|
| full-build-debug-accepted | 0 | 13.21 | full package build; source MATCH |
| full-test-debug-accepted | 0 | 23.37 | 57 tests / 9 suites; source MATCH |
| full-build-release-accepted | 0 | 214.43 | full package build; source MATCH |
| full-test-release-accepted | 0 | 232.9 | 57 tests / 9 suites; source MATCH |
| Independent public consumer | 0 | 258.95 | Only LiquidVapor/Vapor imports; same 31 upstream states |

Final shipping source/test/example snapshot SHA-256:
`b11d8fdf872c7ba011809b264f4d7547abd712015d175fc50a0882849b4ba44c`.
Generated root Package.resolved SHA-256:
`96607a33c9927fbc73932604c86343a667dd5c5aabb6783778f93566cc39394e`.
All four native lanes used identical inputs and lock before/after. See
FINAL_NATIVE_VERIFICATION.json under logs/O0_5. The original four 39-test core
Debug/Release/ASan/TSan receipts remain valid for their unchanged eight core files;
they are preserved and not presented as new full-Vapor sanitizer runs.

The selected package manager is the installed Swift 6.4 release binary with
Xcode's unmodified compiler, SDK and manifest/plugin libraries. Xcode's bundled
SwiftPM still has an unexplained bounded noncompletion on the one-pin Vapor root.
No internal SwiftPM bug or particular upstream fix is certified. Full native
build/test jobs are serialized within this workspace, with unrelated-project
activity recorded; whole-host exclusivity is not claimed.

Remaining limits: final canonical-equivalent partial-name release policy;
full-Vapor ASan/TSan; macOS 26.2 runtime-floor and Linux/remote CI qualification;
measured adapter peak retention/unified cumulative metering; maintainer copyright
and publication decisions. No loader, cache, LiquidCodable, request projection or
other feature wave is started. Read GRAPH_REPRO.md, VAPOR_HTTP_RESULTS.md,
CAPABILITY_MATRIX.md and NEXT_GATE.md for the scope of these results.
