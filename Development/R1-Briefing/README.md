# Swift-Liquid-Vapor — O0.5 Control-Tower Acceptance + R1 Release-Hardening Handoff

**Date:** 2026-10-16
**Review subject:** user-supplied `Swift-Liquid-Vapor-O0_5-2026-10-16.zip`
**Repository:** independent `Swift-Liquid-Vapor` SwiftPM package, product `LiquidVapor`
**Disposition:** **ACCEPT native O0.5 engineering qualification; HOLD publication and unrestricted compatibility claims.**

This packet is a **review and next-wave Codex briefing**, **not** a replacement for the O0.5 return archive. Preserve the original evidence zip, source branch and lock. No upstream changes, production release, remote push, tag, repo merge, or Vapor 5 upgrade are authorized by this packet.

## Primary links in this packet

- [`REVIEW.md`](REVIEW.md) — source/evidence findings and precise acceptance decision
- [`CODEX_KICKOFF.md`](CODEX_KICKOFF.md) — executable R1 handoff
- [`GATES.md`](GATES.md) — ordered work and stop conditions
- [`CI_AND_SWIFTPM.md`](CI_AND_SWIFTPM.md) — make ordinary CI reproducible after graph success
- [`PARTIAL_NAME_POLICY.md`](PARTIAL_NAME_POLICY.md) — aliasing, root/partial lookup, supported naming profile and upstream RFC
- [`HTTP_SECURITY_AND_SEMANTICS.md`](HTTP_SECURITY_AND_SEMANTICS.md) — HTTP/redaction/escape/error tests
- [`SANITIZERS_AND_PORTABILITY.md`](SANITIZERS_AND_PORTABILITY.md) — ASan/TSan, minimum floor, release scope
- [`RELEASE_CHECKLIST.md`](RELEASE_CHECKLIST.md) — prepublication decision matrix
- [`TEST_PLAN.json`](TEST_PLAN.json) — 25 proposed test obligations, not yet executed
- [`SOURCE_PINS.json`](SOURCE_PINS.json) — frozen commits, qualified state, primary source anchors
- [`EVIDENCE_AUDIT.json`](EVIDENCE_AUDIT.json) — what we independently checked on the return archive
- [`KICKOFF_PROMPT.md`](KICKOFF_PROMPT.md) — small Codex initiation message

## What is already done

Real native Swift 6.4 + pinned Vapor 5 beta.4 Debug and Release builds; 57 passing tests in each configuration; Vapor 5 `ViewRenderer` conformance, in-memory and localhost HTTP witnesses; an independently compiled consumer; a generated 31-pin lock; strict source invariants; code and tests consistent with the bundle. These are reviewed return receipts, **not locally repeated macOS executions**.

## What R1 is (and is not)

R1 is **Release Candidate Evidence, CI Portability, and Naming/Safety Contract Closure**. It is intentionally not a new feature wave. No loaders, caches, `LiquidCodable` product, request projection, new Liquid dialect, HTML sanitizer, persistent storage, bulk refactor, or performance optimization. It should leave the shipping engine/adapter unchanged unless a concrete, independently testable blocker requires a small repair.

## Codex authority

Implement local improvements to `Swift-Liquid-Vapor` only; conduct clean-run CI and sanitizers; prepare a *proposal* for upstream scalar-exact template-name identity. **Do not edit `Swift-Liquid` or `Vapor`**, silently re-pin, create a release tag, merge, push or publish. Any release-policy decision still needs maintainer sign-off.
