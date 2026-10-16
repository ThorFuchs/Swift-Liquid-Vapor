# R1 follow-up

O0.5 is accepted for its executed native scope. Current release-hardening evidence,
62-test Debug/Release qualification, cold-resolution reproducibility, actual HTTP
disclosure probes, sanitizer outcomes and remaining decisions are in
`Documentation/Qualification/R1/STATUS.md`. The original O0.5 receipts below remain
historical and unchanged; no remote CI or macOS 26.2 runtime pass is inferred.

# Native qualification — 2026-10-16, O0.5 return

**Full local native Debug/Release qualification PASS; maintainer review pending.**
Both builds and complete 57-test / nine-suite runs exit 0 with strict Swift 6
concurrency and root warnings as errors. The separate public example consumer
builds using only LiquidVapor and Vapor imports. Native compiler object symbols
and executed existential calls witness the actual ViewRenderer protocol. Real
ServiceConfiguration, withApp, response bytes and localhost HTTP routes pass.

Baseline `c594cd30527bb725a31662144df5efcf0e4aaea5` is preserved on the earlier
branch. This wave is on `codex/o0-5-graph-native-vapor`, with no merge, adapter
release tag, remote push or publication. Exact delivered source/parent identity
is in the packet's SOURCE_AND_LOCK.json and Git bundle.

Normal resolution succeeds with the candidate removed. The genuine 31-pin root
lock SHA-256 is `96607a33c9927fbc73932604c86343a667dd5c5aabb6783778f93566cc39394e`.
All materialized revision states were independently audited; both frozen direct
commits and their tracked sources remain unchanged. The selected package manager
is installed Swift 6.4 release, with Xcode 27.2's actual compiler, SDK and supported
manifest-library override. Xcode's bundled SwiftPM still has bounded unexplained
noncompletion; no precise internal bug cause is claimed.

All four final native lanes have matching before/after shipping source/test/example
snapshots and the same lock. The old accepted 39-test core Debug/Release/ASan/TSan
receipts still match their unchanged eight core files. Full Vapor sanitizers are
not executed. Source, fixture, log and compiler evidence are under
Evidence/O0_5-2026-10-16; earlier failures are preserved under Evidence/Native-2026-10-16.

Seventeen requests truly overlap inside a shared renderer/filter in both native
in-memory and live socket tests. Sixteen succeed with disjoint exact bytes; one
host error returns 500 without affecting them. Populated header/cookie/auth/session
sentinels are absent from output. Raw and escaped Unicode bytes, 13 failure routes,
early cancellation and cancellation after real Liquid output are qualified.

The canonical-equivalent partial-name dictionary limitation and final release
policy remain explicitly deferred in ADR-004. Separate finite budgets do not
establish one cumulative ledger or measured adapter peak RSS. Linux, remote CI and
runtime verification at macOS 26.2 remain deferred; this host is macOS 27.0 arm64,
Apple Swift 6.4 swiftlang-6.4.0.34.1, SDK 27.2. Read O0_5/STATUS.md,
GRAPH_REPRO.md, VAPOR_HTTP_RESULTS.md and CAPABILITY_MATRIX.md for precise scope.
