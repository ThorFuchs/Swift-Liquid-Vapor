# R2 Return Package Contract

Deliver an inspectable `Swift-Liquid-Vapor-R2-Return-YYYY-MM-DD.zip` (or equivalent dated name). Every file and report must be tied to exact source, lock and execution toolchains. Do not mark a scenario PASS without a successful witnessed command and result. Failure logs and resource stops must remain retained or pointer-verifiable.

Required:

```
Return/
  STATUS.md                    # all R2-G0..G6 gates, PASS/PARTIAL/BLOCKED/NOT_EXECUTED
  SOURCE_BASELINE.json         # R1 commit, branch, new diff, upstream SHAs, lock sha, source hashes
  CI_TRUST_REVIEW.md           # PR/fork vs self-hosted event trust matrix and implementation
  CI_RUN_REPORT.json           # actual external CI run info, or reason BLOCKED (never fabricate URL)
  HTTP_POLICY_AND_TESTS.md     # policy, exact status/media/log rules, test receipts
  UNICODE_POLICY_DECISION.md  # A/B decision, explicit maintainer approval status, test or RFC
  TSAN_PLATFORM_STATUS.md      # one-pin issue/report proposal, ASan, runtime witness if any
  LEGAL_AND_RELEASE_DECISION.md
  TEST_REPORT.md              # Debug/Release/ASan + consumer; outstanding TSan tracked
  R2_CASE_RESULTS.json        # per proposed case evidence/outcome, not inflated totals
  COMMANDS_AND_TOOLCHAIN.md   # exact shell/tool args, version strings, exits/timeouts
  MANIFEST.sha256             # every included artifact file with deterministic paths
  logs/                       # new native receipts and failed attempts, secrets redacted
  source.git.bundle or PATCH  # source history evidence when changed; full source snapshot if practical
```

If the remote/runner is absent, return `CI_RUN_REPORT` with `status: BLOCKED`, `reason` and local toolchain receipts; **omit fabricated remote job IDs**. If no maintainer decision is supplied, record `decision_status: PENDING` rather than marking release PASS. If one test fails, include source, expected/actual bytes and problem classification, plus the next bounded fix.

Return review should be able to answer: Did `LiquidVaporRenderer` and the model converter change? Did all current pinned upstream SHAs change? Which conformance claims are supported on macOS 27 vs 26.2? Can arbitrary contributor code reach persistent CI runners? Are ordinary host failures safe in Release and Debug? Do dynamic template selectors have byte-exact security semantics? Does a sanitizer lane actually reach runtime tests?

No remote push, merge, PR, tag, release, GitHub settings mutation, source upstream edit or outside workflow action without explicit prior authorization.
