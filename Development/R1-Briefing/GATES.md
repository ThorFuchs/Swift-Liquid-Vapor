# R1 Workplan — Small, proof-driven release-hardening wave

**Priority order:** R1G0 → R1G1 → R1G2 → R1G3 → R1G4 → R1G5 → return. No automatic release.

| Gate | Work | PASS evidence | If blocked |
|---|---|---|---|
| **R1G0** | Verify exact c1fea231 commit, branch, original O0.5 803-entry artifact, pinned upstream and 31-pin lock | Manifest and clean source receipt, unchanged signature/API | Stop and reconcile existing work; never overwrite |
| **R1G1** | Fresh local + actual clean CI runner toolchain graph | One normal resolver-generated root lock, identical pins, Debug/Release build and tests; full commands/exits | Return reproducible PM failure and CI status BLOCKED; do not weaken SDK |
| **R1G2** | Partial name aliasing disposition | Executed name matrix; documented prerelease limitation or proven restricted profile; upstream RFC only | Mark stricter identity unsupported, obtain maintainer policy |
| **R1G3** | HTTP failure redaction and escaping | Exact error body/header/media/status assertions with real Vapor HTTP; no partial success, no sensitive sentinels | Narrow fix or explicit security release blocker |
| **R1G4** | Sanitizers, target-floor & output memory study | Full Vapor ASan & TSan receipts where supported; macOS 26.2 execution or honest limitation; bounded buffer overlap review | Deferred with platform/disk/toolchain evidence, never pass |
| **R1G5** | Docs / legal / clean artifact | CI/README alignment, NOTICE maintainer review proposal, no unexpected public API changes, `git diff --check` clean, release-candidate artifact checksums | Return missing decisions; no tag or publication |

## Acceptance rubric

**R1 PASS** requires: demonstrated reproducible CI with actual package resolution; preserved 57/57 Debug+Release on final source; verified HTTP negative-data response handling; explicit maintainer-ready canonical name policy; provenance/NOTICE review; all feature limits stated truthfully. Sanitizer/OS-floor support claims are only allowed with executed evidence. Publication remains separate even if all engineering gates pass.

**R1 PARTIAL** is a valid outcome when runner, sanitizer, minimum OS or upstream naming policy is unavailable. Do not report unsupported work as complete.

**R1 FAIL** if: import another Liquid engine, rewrite pinned upstream, claim exact UTF-8 names through Swift String dictionary, falsify a normally generated lock, mislabel a timeout as success, leak secrets or publish/tag without approval.

## Beyond R1, not authorized now

`LiquidCodable` optional package ownership; request-context projection API; asynchronous template-source provider; prepared bundle reload/cache invalidation; writer/streaming API; resource metering shared with Liquid; direct macOS/Linux portability expansion; performance laboratory work (EngineBench). These require separate architecture/release decisions.
