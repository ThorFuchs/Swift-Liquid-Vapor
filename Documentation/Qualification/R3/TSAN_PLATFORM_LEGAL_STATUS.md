# Sanitizer, runtime and owner gates

R3 host full ASan **PASS**, six tests in three suites on the same final source as Debug/Release. Actual instrumentation is verified in five artifacts: host policy, adapter renderer, engine, Vapor Application and test executable; runtime linkage is captured. This is new native evidence, not inferred from R2. Root's unchanged 62-test Debug/Release/ASan lanes remain accepted **historical R2** evidence, not new R3 executions.

Full TSan: **BLOCKED**, compiler failure before tests (tests=0). Preserve [sanitized issue draft](TSAN_ISSUE_DRAFT.md) and exact R1/R2 logs. Swift Collections 1.6.0 / pinned Swift 6.4 lifetime-dependent RigidDeque deinitializer compilation failed; the Debug control passed. This is a compiler/dependency qualification failure, not a demonstrated data race, nor proof of compiler root cause. No expensive historical rerun, dependency upgrade, sanitizer disablement or test removal is used to manufacture PASS. The issue remains unposted.

Minimum macOS 26.2: **NOT_EXECUTED**. Actual local runtime remains macOS 27.0 arm64; matched SDK is 27.2. Deployment-target metadata is not execution on 26.2. No compatible 26.2 target host was supplied or discovered in the reviewed environment. No platform floor or toolchain change is made.

LICENSE and NOTICE bytes remain unchanged. The R2 31-package/55-file notice ledger is retained in the immutable original archive and clean checkout audit is repeated. It is provenance, not legal certification. Owner copyright/NOTICE, Apache original-source/MIT-upstream attribution, contributor and linked distribution review remain **PENDING**. No license, contribution terms, CLA or DCO is invented.

Public beta/stable, remote CI/runner setup, upstream exact registry implementation, posting TSan issue and any graph/toolchain/platform revision all require separate owner decisions. R3's local engineering scope does not grant publication authorization.
