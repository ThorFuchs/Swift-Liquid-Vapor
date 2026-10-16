# R1 release-hardening return — 2026-10-16

**R1 PARTIAL. No publication.** Accepted baseline
`c1fea23150a9e82ee935db1b64f480be76ebb646` is preserved on its original branch;
R1 work is on `codex/r1-release-hardening`. Exact delivered commit, parent, source
tree and changed files are recorded in the packet's PINNED_BASELINE.json.

| Gate | Status | Evidence / remaining condition |
|---|---|---|
| R1G0 | PASS | Clean c1fea231 baseline; original 803-entry archive verified; frozen direct pins and generated lock preserved |
| R1G1 | BLOCKED | Fresh local cold graph and native builds pass; actual external CI runner unavailable, workflow proposed only |
| R1G2 | PASS | Runtime Unicode counterexamples and suffix matrix executed; decision-ready A/B policy; public choice remains DEFERRED |
| R1G3 | PARTIAL | Real TCP error body/header/log disclosure characterized; fixed-envelope host proposal passes; deployment policy review pending |
| R1G4 | PARTIAL | Full ASan PASS; TSan compile BLOCKED with one-pin repro; macOS 26.2 runtime NOT_EXECUTED; controlled RSS measured |
| R1G5 | PARTIAL | Source/API/provenance/hygiene and inspectable return; initial copyright/license approval pending |

Full native Swift 6.4 Debug and Release pass 62/62 tests in 12 suites each, with
all original 57 tests unchanged. All four final native lanes share source/test/
example snapshot `86d0aeae1e7db66c4650bd313e6c492a273814e8cbea77e4a0528200f4520b55` and lock
`96607a33c9927fbc73932604c86343a667dd5c5aabb6783778f93566cc39394e`. Sources/LiquidVapor and Package.swift are byte-identical
to the baseline. Both upstream revisions remain frozen: Swift-Liquid fb81cf4 and
Vapor 88754c7. Cold resolution generated the same 31-pin lock without a candidate.

| Native lane | Exit | Seconds | Tests / suites |
|---|---:|---:|---|
| cold-normal-resolve | 0 | 185.45 | build/resolve |
| final-build-debug | 0 | 23.32 | build/resolve |
| fresh-test-debug-third | 0 | 12.28 | 62 / 12 |
| final-build-release | 0 | 328.26 | build/resolve |
| final-test-release | 0 | 244.93 | 62 / 12 |
| isolated-memory | 0 | 3.12 | 1 / 1 |
| full-address | 0 | 583.45 | 62 / 12 |
| full-thread | 1 | 195.4 | NOT_EXECUTED (compile failed) |
| consumer-normal-resolve | 0 | 65.16 | build/resolve |
| consumer-test-debug | 0 | 237.94 | 1 / 1 |
| consumer-test-debug-suspended | 125 | 100.18 | NOT_EXECUTED (disk guard) |
| consumer-test-debug-suspended-accepted | 0 | 113.97 | 2 / 2 |

Independent consumer: exit 0; 2 test(s). Its product imports only LiquidVapor and
Vapor; its separate test target executes scoped real TCP and application shutdown.
Consumer repository cache is a declared independent writable warm APFS clone;
the adapter's first cold normal resolve used empty paths and no lock.

Detailed commands, exit codes, source/lock before/after, versions, binary hashes,
process/disk samples, case results and raw logs are under logs/R1. The unchanged
original O0.5 evidence ZIP is included under prior/ with its verified SHA-256.
Two corrected test-harness compile failures and all API extraction setup failures
remain visible. No failed or unavailable lane is counted as a pass.

Before public deployment: provision and run actual CI, choose the documented name
policy or separately approve upstream work, review response/logging redaction,
confirm NOTICE/copyright and decide any unqualified sanitizer/platform exception.
macOS 26.2 is declared but not runtime-tested; Linux/other platforms are unexecuted.
No merge, push, remote PR, tag, release, upstream edit or dependency re-pin occurred.
