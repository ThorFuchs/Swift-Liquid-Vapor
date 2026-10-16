# R4 checkpoint — 16 October 2026

**Runtime source frozen at R3; PUBLIC RELEASE HOLD.** The only consumer-facing edits clarify the root and host README. No adapter/example/test runtime source, pin, workflow, LICENSE or NOTICE changes. R4 prepares decisions and the conditional upstream/downstream plan; it does not authorize or implement that plan.

| Packet gate | Disposition | Evidence / remaining boundary |
| --- | --- | --- |
| V0 | PASS | R3 SHA/tree, 795-entry archive, complete source maps/locks and exact bundle/patch reconstruction verified; original failures retained |
| V1 | PASS clarity and affected native reruns | Fresh-app complete stack, no preservation/automatic logging, NoOp losses and isolated exporter; fixed protocol/error-cookie/2xx/HTML limits explicit |
| V2 | PASS decision ledger; approvals PENDING | One owner sheet; B recommended for eventual stable, A restricted trusted beta only; no implied choice/signatures |
| V3 | BLOCKED external CI | No adapter remote/authorized runner/run ID; retained 90-case model only, no new surrogate; operator checklist ready |
| V4 | DESIGN READY; owner coordination remains conditional | Eight engine overload families plus separate exact root/partial bundle and renderer proposal; actual upstream refs/worktrees inspected read-only; U-series NOT_AUTHORIZED, SX NOT_RUN |
| V5 | Compact return and freeze | Diff/delta bundle, changed tracked files, new receipts and original R3 pointer; final companion verification checks manifest and exact reconstructed tree |

Root native snapshot remains `86d0aeae1e7db66c4650bd313e6c492a273814e8cbea77e4a0528200f4520b55` (21 inputs); host remains `f2a5e7200541a84ebc7b1d5a09a397a3a1b4a8f63957fa8f818e2cdb6431e74a` (seven inputs). Root 62-test lanes remain historical R2. R4 repeats only the existing six host test functions per Debug/Release/ASan lane because the direct V1 instruction explicitly requires them after documentation edits; TESTS_AND_COMMANDS.md records actual new results, not relabeled R3 runs. New R4 host Debug, Release and full ASan each passed 6/6 tests in three suites with identical R3 source/lock, 504 freshly captured closed failure envelopes and 306 typed sink events. ASan instrumentation was verified in host, adapter, engine, Vapor and test artifacts. There are no new engine-registry or adapter exact-name tests.

Remote Swift-Liquid main was read as `1c37b11f1487453772aaae9e6be0cfd75ab2af01`; the adapter remains pinned to `fb81cf4`. Five observed upstream worktrees were clean. LQ1-R2 has independent parser/cycle/runtime changes; no LQ2-named ref was observed, so full owner coordination must be repeated before U0. No fetch, checkout, rebase or upstream edit occurred.

Outstanding: CI_BLOCKED; TSAN_BLOCKED_BEFORE_TESTS/tests=0; actual macOS 26.2 NOT_EXECUTED; owner naming, production-host policy, copyright/NOTICE/legal and publication approvals PENDING. No remote/runner mutation, push, merge, PR, issue posting, tag, release or package publication. Freeze this Vapor checkpoint; the next meaningful step is a separately approved core exact-registry sprint followed by separately approved adapter migration, or an explicit restricted-beta/operator decision. No automatic fifth hardening wave.
