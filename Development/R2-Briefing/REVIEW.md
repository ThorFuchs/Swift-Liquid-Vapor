# R1 Source and Evidence Review — Swift-Liquid-Vapor

**Original return:** `Swift-Liquid-Vapor-R1-Final-2026-10-16.zip`
**Original archive SHA-256:** `8d8fc66ce2ecb36e5d535ed25958ce80d6be702258514be5a05beb3dbaee9c64`
**R1 branch:** `codex/r1-release-hardening`
**R1 HEAD:** `f4e6578204ea327df48263dac6c1f309cbbe7f75`
**Accepted prior O0.5:** `c1fea23150a9e82ee935db1b64f480be76ebb646`
**Swift-Liquid:** `fb81cf4ff01f1bf098ceb5fff65638b1271294e0` (1.3.1)
**Vapor:** `88754c79b3bb298e2ff2765b092691aae8c757b1` (5.0.0-beta.4)

## Control-tower disposition

**Accept R1 engineering evidence at its stated scope; public release is HOLD.** The implementation is real, the native tests are substantial, and no shipping API/source changes were introduced after O0.5. Codex's self-assessment `R1 PARTIAL` is accurate: it does *not* imply failed native rendering. It records the outstanding CI, security-policy, Unicode identity, sanitizer/platform and maintainer-approval gates.

## Independent review evidence

- Uploaded ZIP: CRC verified; **775/775** non-manifest entries matched their individual SHA-256 values; no missing/extra records.
- Git bundle: `git bundle verify` succeeded, preserved the claimed full history, including O0.5 and R1 branch references; `git fetch` verified R1 HEAD `f4e657...`.
- Compared accepted O0.5 vs R1 commit: `Package.swift` and all four `Sources/LiquidVapor/*.swift` files are unchanged (Git diff name check).
- Checked the 21-file exact source/test map in `logs/R1/FINAL_NATIVE_VERIFICATION.json` against the returned `source/` bytes: all matched, and the recorded composite SHA-256 `86d0aeae1e7db66c4650bd313e6c492a273814e8cbea77e4a0528200f4520b55` recomputes correctly.
- Native execution and sanitizer test outcomes below were read from Codex's receipts. **Not independently executed here.**
- The publicly accessible GitHub lookup for `ThorFuchs/Swift-Liquid-Vapor` returned `NOT_FOUND` during this review. That means no remote is accessible through the connected GitHub view—not a categorical statement about private or other remote repositories. The local R1 source records an empty Git remote list.

## Native qualification

| Lane | R1 outcome | Scope |
|---|---|---|
| Cold native `swift package resolve` | **PASS**, 185.45 seconds | Empty independent caches, no initial lock; generated 31-pin lock matches approved bytes |
| Native Debug build + test | **PASS**, 62/62 tests, 12 suites | Pinned Swift 6.4/Xcode 27.2 selection, unchanged source snapshot |
| Native Release build + test | **PASS**, 62/62 tests, 12 suites | Same exact source/lock |
| Full-package AddressSanitizer | **PASS**, 62/62 tests, 12 suites | Instrumentation receipts include adapter, Liquid, Vapor and executable |
| Full-package ThreadSanitizer | **BLOCKED**, compilation exit 1 | Before any test ran; minimal Collections 1.6.0 reproducer matches |
| Public independent consumer | **PASS**, 2/2 Debug tests | Own graph; real TCP lifecycle plus parked-filter cancellation test |
| Remote GitHub Actions | **NOT EXECUTED** | No configured remote/runner witness |
| macOS 26.2 runtime | **NOT EXECUTED** | Actual execution host macOS 27.0; compiler target alone is not runtime testing |

R1's additional 25-case project matrix records 18 `PASS`, four `PARTIAL`, one `BLOCKED`, and two `NOT_EXECUTED` items. These are *gates/scenarios*, not 25 separate Swift test functions. Earlier harness failures, an ENOSPC packaging attempt, resource-stop retries and repaired symbolgraph extraction all remain in the original evidence and are not counted as passing runs.

## Architecture and source findings

1. `LiquidVaporRenderer` is a value-type `ViewRenderer, Sendable`; `for(_:)` returns immutable `self`, not captured `Request` state; both render entry points call the common cancellation-aware `finalizeView`. It does not implicitly expose headers/auth/session or install HTTP middleware.
2. `LiquidVaporTemplates` parses and freezes explicitly supplied sources under source/name/count bounds; it rejects declaration duplicates and canonical-equivalent aliases. Both `template(named:)` and Swift-Liquid's partial lookup use native `[String: LiquidTemplate]`, causing real runtime aliasing for different scalar spellings.
3. `LiquidVaporContextEncoder` has checked admission for integer range, finite floating-point, unsupported Foundation/host types, exact Unicode key duplicates, breadth/depth and string bytes. The upstream Liquid engine's numeric domain remains `Int` + finite `Double`; no exact decimal claim is made.
4. The exact 31-pin dependency lock has SHA-256 `96607a33c9927fbc73932604c86343a667dd5c5aabb6783778f93566cc39394e`; clean source audit recorded checkout HEADs matching all 31 pins. No upstream files were modified.
5. R1 retains real localhost error tests: 15 error types × four host configurations × three passing native lanes = 180 recorded responses. Raw-error disclosure appears in Debug, and `AbortError` reason/header information remains exposed in Release. Test-only fixed-envelope/no-raw-log middleware is proven but is **not applied by the adapter**.
6. R1 standalone suspended-cancellation consumer explicitly parks an async filter via a continuation, confirms suspension, cancels, resumes, and observes cancellation without partial View output; 2/2 tests pass. It does **not** establish client-disconnect cancellation.
7. `LiquidVaporTemplates` currently has a root name-byte **declaration** capacity, not a general runtime requested-name length meter. Caller-provided dynamic selected names require additional host validation or a separately reviewed upstream exact-name registry.
8. R1's controlled process RSS high-water experiment demonstrates overlapping materializations; it is not a peak-live allocation proof and should not become a performance or memory guarantee.

## Priority findings

**P0 — CI trust boundary before repo publication.** `.github/workflows/ci.yml` combines `pull_request` trigger with persistent `self-hosted` runner labels. Fork approval does not sandbox arbitrary contributed code. Harden the triggers, workflow token permissions, isolation and self-hosted branch trust policy before enabling. The actual remote/runner is currently not evidenced.

**P0 — Host HTTP error policy before production use.** The adapter intentionally propagates errors. It should not silently install a policy that alters Vapor. Provide tested, host-owned middleware configuration and an explicit secret-free response/logging contract. Default Vapor Debug/release `AbortError` semantics must not be confused with safe production redaction.

**P1 — Unicode runtime identity.** Counterexamples for composed/decomposed `é` and ASCII `K` versus Kelvin sign demonstrate canonical lookup ambiguity. Candidate A (trusted names for clearly marked beta, with hard limitations) is possible; Candidate B (scalar-exact upstream registry) is needed for a general exact-identity claim. Neither is implicitly approved.

**P1 — Sanitizer/platform closure.** ASan qualified; full TSan blocked by a reproducible compile failure in transitive Swift Collections 1.6.0 with Swift 6.4 thread instrumentation. No race-free claim. macOS 26.2 minimum has not been runtime-tested. A carefully documented prerelease exception, an approved toolchain correction or additional host may close specific gates; do not claim PASS without running them.

**P1 — Legal/publishing.** Original Apache-2.0 terms, contributor attribution, MIT/Apache transitive notices and publication rights require maintainer sign-off. No push/merge/tag/release is approved.

**P2 — Evidence footprint.** R1 branch adds 203 file changes, predominantly evidence and development records, including several multi-megabyte reclaimed-output hash manifests. Do not delete historical audit material. Review whether complete raw receipts belong in versioned source or in immutable release assets, retaining cryptographic manifests and stable references; no rewriting immutable Git history.

## Recommendation

Next wave: **R2 — Release Policy Closure & External Qualification**, not new features. A narrow Codex session can harden the workflow and host integration examples, produce decision-ready policies, and attempt actual CI only after a trusted runner and accessible repository are available. If those prerequisites are missing, return a true `BLOCKED` state plus usable CI plan and the completed local work. No public release yet.
