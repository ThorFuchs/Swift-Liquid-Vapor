# R2 CI and Supply-Chain Qualification

## Verified baseline

R1's `.github/workflows/ci.yml` triggers on `push: main`, **all pull requests**, and `workflow_dispatch`, with `runs-on: [self-hosted, macOS, ARM64, swift-6.4]`. It requires operator-provided `R1_XCODE_DEVELOPER_DIR` and `R1_SWIFT_TOOLCHAIN`. Its `Scripts/ci_r1.py` performs a strictly checked toolchain/SDK/ManifestAPI selection, cold normal resolver, frozen lock comparison and Debug/Release builds/tests; the exact local `Package.resolved` lock has 31 pins.

**Security issue:** code changes from PRs can be executed by a persistent self-hosted runner. Even if GitHub asks for maintainer approval, approval is not sandboxing. A malicious or compromised PR can inspect the persistent runner, local toolchains/cache and secrets or perform arbitrary actions unless the runner is isolated and its credentials/network/persistence are constrained. Do not enable this configuration for untrusted contributors.

## Recommended immediate design

1. Limit powerful self-hosted jobs to `workflow_dispatch` by maintainers and protected trusted-branch `push`; document which commit/event is trusted. For PR checks, either use verified isolated ephemeral runners or a hosted environment that meets toolchain requirements. A GitHub fork PR should never automatically gain persistent self-hosted execution.
2. Explicit `permissions: contents: read` (and least privileges per job), avoid inherited elevated tokens, no secrets in PR jobs, and avoid `pull_request_target` with fork checkout. Pin workflow actions by immutable SHAs when production hardening policy permits and review action version updates.
3. Protect caches from untrusted writes, isolate build/scratch/source directories per job, set resource/disk limits, and enforce source/lock checkout cleanliness. No `sudo` changes to shared toolchains. Limit network destinations where possible.
4. Preserve the good `ci_r1.py` strict mixed Xcode/SwiftPM selection and lock hash. Use immutable upstream SHAs and compare freshly resolved graph against the 31-pin record; do not auto-upgrade dependencies.
5. On cold checkout, require a valid configured trusted runner. A local Mac execution does not satisfy external CI: capture actual GitHub workflow run ID/URL, event, SHA, runner/toolchain attestation, artifact hashes, test suite counts and terminal exit.
6. If a remote does not exist, prepare verified workflow files and a maintainer setup checklist. **Do not create a public/private repo, push code, or change repo settings** unless separately authorized.

## Xcode/SwiftPM qualification

R1 selected release SwiftPM 6.4 plus Xcode 27.2 compiler, SDK and ManifestAPI/PluginAPI; it generated the accepted lock from an empty scratch/cache profile in 185.45s. The Xcode-bundled `swift package resolve` previously stalled and has not been root-caused. Retain that negative result; it is not license to silently substitute arbitrary tool binaries or treat the resolution as fixed for all environments.

The root's deployment target is macOS 26.2; the actual run was on macOS 27.0 with Xcode 27.2. A compiled minimum target is not a macOS 26.2 runtime witness. Record the SDK/build-version discrepancy transparently. Avoid calling a new checkout/release reproducible until independent clean-runner evidence exists.

## Acceptance record

`CI_SECURITY_REVIEW.md`: event-to-runner trust matrix; credentials and cache posture; proof that fork PRs cannot reach persistent runners.

`EXTERNAL_CI_RECEIPT.json`: actual run ID, hosted URL and event; absent if no runner. Do not synthesize. `BLOCKER.md` if external prerequisite unmet.

`PIN_LOCK_REPORT.json`: expected/observed 31 revisions with exact commit SHAs and lock hashes; not just `swift package resolve` exit 0.

`FINAL_TEST_REPORT.md`: Debug/Release/ASan/SAN statuses with source/lock snapshots, wall duration for reproducibility (not performance), compiler, SDK, OS and stdout/stderr log digests.
