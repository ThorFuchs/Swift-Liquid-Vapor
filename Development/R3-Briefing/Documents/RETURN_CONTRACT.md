# R3 Codex Return Contract

Return one self-contained dated ZIP with a full new source delta and immutable provenance. A successful R3 *research/design* outcome may leave real remote CI/TSan/macOS26.2 as BLOCKED/NOT_EXECUTED; those are **not** fictitious passing checks.

```
Swift-Liquid-Vapor-R3-Return-YYYY-MM-DD/
  STATUS.md                        # each R3-G0..G6 PASS|PARTIAL|BLOCKED|NOT_EXECUTED
  SOURCE_BASELINE.json             # parent f9c85e8, new commit, tree SHA, changes and locked dependencies
  HOST_MIDDLEWARE_ADR.md           # actual Vapor 5 chain ordering and safe host usage
  HOST_POLICY_TESTS.md             # real TCP test counts, statuses, header/body/event/log evidence
  HOST_SOURCE_AND_LOCK.json        # exact host source hashes, root/host locks
  SCALAR_EXACT_UPSTREAM_RFC.md      # separate Swift-Liquid model and test matrix, no upstream code pushed
  NAMING_RELEASE_DECISION.md       # A/B choice, owner status, exact limitations
  CI_OPERATOR_CHECKLIST.md         # confirmed selected workflow/runner or BLOCKED
  EXTERNAL_CI_RECEIPT.json         # only actual run ID/URL; null if absent
  TSAN_PLATFORM_LEGAL_STATUS.md    # actual ASan, blocked TSAN/26.2 and license approval state
  TEST_RESULTS.json                # case-by-case executed/skipped/blocked; no padded totals
  SOURCE_DIFF.patch                # changes since R2 parent (or full Git bundle when needed)
  logs/                             # native failures and passing receipts, sanitized secrets
  MANIFEST.sha256
```

Each executed test must identify actual compiler/SDK and source/lock hash; the prior 62-test and five-test lanes remain historical unless rerun after modifications. Separate the shipping root's tests from the standalone host package tests. A build run that does not reach the Swift compiler or test runtime must not count as passing. Preserve source snapshots and failed attempts without rewriting R2 history.

No fabricated remote URLs, external-run IDs, package publication, TSan pass, OS floor witness, or approved naming path. If a new host-policy composition cannot preserve existing middleware, return a *restricted fresh-app-only example* and mark generic drop-in usage unsupported. If the upstream registry needs Swift-Liquid source changes, hand off a separate RFC and stop before editing upstream. A maintainer can then authorize a new dedicated upstream implementation wave.
