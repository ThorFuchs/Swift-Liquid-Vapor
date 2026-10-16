# Swift-Liquid-Vapor — R2 Control-Tower Handoff

**Issued:** 16 October 2026
**Proposed wave:** R2 — Release Policy Closure & External Qualification
**Disposition of R1:** **Engineering ACCEPT (qualified lanes); R1 PARTIAL; PUBLIC RELEASE HOLD.**

This is a **handoff to the existing Codex implementation train**. The original `Swift-Liquid-Vapor-R1-Final-2026-10-16.zip` remains the immutable evidence. This packet does not alter or replace the source repository, perform a remote action, or authorize publication.

## Next move

1. Read `REVIEW.md` and `CODEX_R2_KICKOFF.md`; preserve commit `f4e6578204ea327df48263dac6c1f309cbbe7f75` and both pinned upstream SHAs.
2. Safeguard the proposed self-hosted CI workflow **before enabling or publishing it**; do not execute fork/contributor code on persistent self-hosted infrastructure.
3. Establish actual external CI and clean consumer evidence **only if a remote/runner is available**. A missing repo/runner remains BLOCKED, not simulated as PASS.
4. Develop a *host-owned*, tested production error/logging policy and truthful user documentation. Do not silently alter the shipping adapter's error propagation or Liquid escaping.
5. Prepare the maintainer's Unicode A/B choice and TSan/OS-platform evidence. Keep release decisions unapproved until explicitly accepted.
6. Return a reproducible R2 status and next-gate or release-candidate recommendation. **Never push, merge, tag or publish without authorization.**

## Main files

| File | Purpose |
|---|---|
| `REVIEW.md` | Source-grounded R1 assessment, receipts, root causes, blocking statuses |
| `CODEX_R2_KICKOFF.md` | Complete gated task order with acceptance and stop rules |
| `GATES.md` | R2-G0…R2-G6 work/exit matrix |
| `CI_TRUST_AND_REPRODUCIBILITY.md` | Live-remote CI requirement, self-hosted runner security, pin/hash discipline |
| `PRODUCTION_ERROR_POLICY.md` | Safe response/logging contract and adversarial HTTP cases |
| `UNICODE_NAME_POLICY.md` | Exact identity decision A/B and security conditions |
| `TSAN_AND_PLATFORM.md` | TSan one-pin repro, external report choice, minimum OS witness |
| `RELEASE_DECISION.md` | Decision sheet for preview/stable vs HOLD |
| `RETURN_CONTRACT.md` | Exact evidence package schema and terminal failures |
| `Fixtures/R2_QUALIFICATION_CASES.json` | Proposed, not executed qualification vectors |
| `SOURCE_LOCK.json` | Current source/graph/evidence hash pins and verification limits |
| `KICKOFF_PROMPT.md` | Short ready-to-paste Codex entry point |
| `Scripts/verify_return.py` | Offline checksum/CRC/source snapshot check for original R1 return |

## Scope decisions

No new `LiquidCodable`, tag/block mechanism, file provider, cache, HTML autoescape mode, streaming renderer, package dependency, or Swift-Liquid/Vapor upstream patch. Those may be future waves. This handoff addresses **release confidence** and user-facing contract closure, not functional expansion.

All review assertions refer to *return-file contents and supplied native receipts* or explicitly documented upstream snapshots. Native Swift 6.4 builds were reviewed from Codex logs and were **not rerun** in this control-tower environment.
