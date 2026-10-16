# Codex R1 Kickoff — Release Candidate Evidence and Contract Closure

**Repo:** `Swift-Liquid-Vapor` (standalone SwiftPM package)
**Start:** returned branch `codex/o0-5-graph-native-vapor` at `c1fea23150a9e82ee935db1b64f480be76ebb646`.
**User intent:** review the O0.5 return, build the NEXT implementation/evidence wave without scope creep.
**Authorization:** perform **R1 release-hardening work only**; **do not** merge, tag, push, publish or mutate upstream repositories without explicit maintainer instruction.

## Read first

1. `README.md` (this briefing packet)
2. `REVIEW.md`
3. `GATES.md`
4. `CI_AND_SWIFTPM.md`
5. `PARTIAL_NAME_POLICY.md`
6. `HTTP_SECURITY_AND_SEMANTICS.md`
7. `SANITIZERS_AND_PORTABILITY.md`
8. `RELEASE_CHECKLIST.md`
9. Live repo `AGENTS.md`, `Documentation/Architecture/CONSTITUTION.md`, `Documentation/Decisions/ADR-004-PARTIAL-NAME-RELEASE-POLICY.md`, `Documentation/Qualification/O0_5/*`, `Evidence/O0_5-2026-10-16/FINAL_NATIVE_VERIFICATION.json`.

## Work in this order

- **R1G0.** Reconcile live branch, exact commit and clean status with O0.5 artifact. Freeze `Package.swift` revisions and real resolver-generated `Package.resolved`. Inspect any prior concurrent changes before touching files. Preserve every original unsuccessful diagnostic and final successful witness.
- **R1G1.** Fix *toolchain-selection reproducibility and CI*, not Vapor or Liquid. Provision a real Swift 6.4/macOS runner. Use a supported SwiftPM selection proven by O0.5 (installed release package manager + matching Xcode compiler/SDK/manifests) with explicitly selected environment. Clean resolution, generated lock equality, subsequent `--disable-automatic-resolution` builds. Make the workflow fail closed on missing toolchain rather than silently fall back to known-stalling package manager. Retain negative Xcode PM evidence; seek precise cause in a bounded separate spike only.
- **R1G2.** Produce a **decision-ready partial-name policy**. Keep the current API and upstream pinned. Test scalar-distinct declarations and *actual runtime lookups* including dynamic include names, canonically equivalent Unicode aliases and suffix precedence. Distinguish source-declaration collisions from lookup identity. Codex may implement an opt-in, rigorously proven naming profile in the adapter only if it does not change existing semantics; otherwise produce a documented limitation/RFC and mark stronger claims blocked. No silent normalizing or upstream edits.
- **R1G3.** Tighten HTTP and security evidence: error responses must not echo secrets (body, content type, headers) or partial success; test production-like vs development diagnostics, raw/unescaped HTML and safe-encoding scope, independent request contexts and cancellation. Work against real Vapor 5. Do not introduce an HTML sanitizer or alternate Liquid rendering mode.
- **R1G4.** Run full-package ASan/TSan with safe disk/workspace preflight if available; record skipped/unsupported as such, never PASS. Qualify actual macOS 26.2 runtime separately where a suitable host/VM exists. Repeat independent consumer and cold clean install. Keep Linux unsupported unless executed.
- **R1G5.** Fix 11 development-only whitespace warnings; review no generated/internal source leaks, `NOTICE`/copyright, exact documentation, ABI/public API snapshot and dependency/license evidence. Produce a release-candidate dossier **without publishing**, complete with raw logs and source/lock digests.

## Critical boundaries

- Shipping `LiquidVapor` remains one library product, depending directly only on pinned `Liquid` and pinned Vapor. No `Leaf`, `LeafKit`, `JSONSerialization`, `AnyCodable`, new renderer, hidden I/O/cache, request-data auto-projection, custom tags, `LiquidCodable` product or new source loader.
- Do not edit `ThorFuchs/Swift-Liquid` or `vapor/vapor`; a scalar-exact upstream map requires its own separately approved RFC/PR. Do not change any canonical Unicode behavior silently.
- Avoid repository-system changes to developer-installed binaries, SDK validation, SwiftPM sandboxing, process limits or global caches. All runner overrides must be supported and scoped to the job.
- Avoid hot performance optimization or benchmarking; new measured retention evidence is correctness/resource research, not performance ranking.
- No release tag, Github upload, pushes, remote PR, npm/VS Code publication, CI settings mutation or licence decision absent explicit approval.

## Stop/branch rules

- If the CI graph cannot be resolved on a declared supported runner, return bounded repro logs, exact environment and a clear status **BLOCKED**, not a green CI claim. Never use a manufactured lock as proof.
- If a strict runtime name identity profile cannot be enforced without upstream work, return a decision RFC with demonstrable counterexamples and honestly narrowed compatibility claims; don't check in a cosmetic source-name filter.
- If a sanitizer or old macOS runtime isn't available, report `NOT_EXECUTED` with resource/matrix evidence. Don't substitute macOS 27 for macOS 26.2.
- If security probes expose a leak, repair only the narrow adapter boundary or prepare a maintainer-reviewed Vapor error-middleware recommendation; requalify with real HTTP and original 57 tests.
- If CI runner availability is blocked, finish safe independent test plans and artifact hygiene, report partial instead of inventing progress.

## Return

Return one dated zip with full source Git bundle or archive, exact diff from `c1fea231`, immutable source/test/example snapshot hashes, revised generated lock, CI runner attestations and full raw logs, R1 gate matrix, partial-name policy decision evidence, HTTP error response samples with sensitive data redacted, sanitizer/minimum-runtime receipts (or explicit defer), license NOTICE proposal, and next release decision. `RETURN_CONTRACT.md` specifies the schema. No publication claim.
