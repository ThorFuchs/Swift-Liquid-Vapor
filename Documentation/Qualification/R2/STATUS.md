# Swift-Liquid-Vapor R2 — 16 October 2026

**R2 PARTIAL; PUBLIC RELEASE HOLD.** Local CI hardening and host policy engineering
are complete. External infrastructure and owner release decisions remain open.
Final commit/tree, patch, source maps and lock hashes are in the return's
SOURCE_BASELINE.json; original R1 branch/checkpoint is preserved.

| Gate | Status | Evidence / remaining action |
|---|---|---|
| R2-G0 | PASS | Exact R1 commit/ZIP/bundle, 21 root inputs, 31-pin lock; separate R2 branch; shipping source/API unchanged |
| R2-G1 | BLOCKED externally; local hardening PASS | No PR trigger; protected-main/opt-in predicate, pinned read-only checkout; 90 local combinations. No remote/runner/run ID; service-side restrictions unverified |
| R2-G2 | PASS local example/tests | Explicit host policy; 234 D/R/ASan TCP failure responses; 401/403/404, typed suspended cancellation and 17 overlapping operations. Host production adoption PENDING |
| R2-G3 | BLOCKED decision; RFC ready | Recommend B for stable, A only owner-approved trusted beta; exact-byte root guidance proven, nested dictionary identity unsupported |
| R2-G4 | PARTIAL | Fresh root 62/62 and host 5/5 ASan. TSan compile BLOCKED/tests 0 with sanitized report. macOS 26.2 NOT_EXECUTED |
| R2-G5 | PARTIAL, decision-ready | Public API/consumer audit; 31-package/55-file notice ledger; copyright/Apache/contribution/distribution approval PENDING |
| R2-G6 | PASS return engineering | Full tracked source, new diff/bundle, generated locks, all new raw failures/receipts, original R1 ZIP and complete manifest; final ZIP verification separate |

Final native root Debug/Release/ASan each pass 62/62 tests (12 suites); the separate
host example passes 5/5 tests (2 suites) per lane, including three environment
arguments. These are separate suites, not an inflated single 67-test root claim.
All runtime evidence here is macOS 27.0 arm64 with reviewed Swift 6.4/Xcode 27.2
selection. No cold/external runner or 26.2 runtime is fabricated. R1's earlier
consumer 2/2 is preserved; new host consumer/TCP execution is independently tied
to its generated 31-pin lock and final six-file source map.

The adapter renderer, context encoder, template bundle, Package.swift and accepted
root lock did not change. Raw Liquid HTML remains raw by default. No loader/cache,
Codable product, request injection, upstream edit or graph upgrade was introduced.
The example's scoped no-op ambient logger and typed exporter are intentional
host policy; no library middleware/global logging default is installed.

The failed first Release run stopped at the 1 GiB reserve before tests, followed
by task-owned hash-preserving cleanup and a distinct accepted receipt. Three
initial example compile errors and a local YAML-parser error were repaired;
all native failure logs and exact pre-repair source hashes/bytes remain inspectable.
Prior R1 stalls/failures remain in the byte-exact original archive.

Next move: owner chooses the naming release path, reviews the host HTTP/logging
contract and attribution/notice sheet, and separately authorizes/provisions trusted
external CI. Then obtain a genuine 26.2 host and approve either the unsubmitted
TSan report or a separately qualified toolchain/graph evaluation. No exception is
silently waived. Until then: **HOLD**, no initial public publication.

No remote creation, push, merge, PR, tag, release, license change or GitHub settings
mutation was authorized or performed. No upstream repository source was edited.
