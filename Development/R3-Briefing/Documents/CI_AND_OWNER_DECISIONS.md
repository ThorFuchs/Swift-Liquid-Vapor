# R3 — CI, Owner Approvals and Release Decision Branches

## Current facts

- R2 has no configured remote and no real GitHub Actions run ID/URL. The installed local tooling and isolated normal resolver were previously qualified on macOS 27.0 arm64 Swift 6.4/Xcode 27.2, but this is **not an external CI result**.
- `.github/workflows/ci.yml` accepts only protected `main` push or maintainer dispatch when `vars.R2_TRUSTED_RUNNER_ENABLED == 'true'`; `pull_request` trigger removed. Read-only token, pinned checkout/artifact actions and local 90-case predicate test are recorded. The job still requires **service-side protection of runner group/workflows and runner-host isolation**, which an isolated YAML condition alone cannot provide.
- GitHub's security docs explicitly warn about public code on persistent self-hosted runners. Runner groups may restrict selected repositories and **selected workflow refs**; a stronger alternative is one-job ephemeral clean execution. An organization/repository owner must provision these controls; Codex cannot claim them from source.

## Owner/operator checklist (not executed)

1. Confirm repository exists and determine private/public visibility. If creating, remote naming and ownership require explicit user action/authorization; do not invent a remote.
2. Choose supported runner model: **preferred for public contributions: ephemeral isolated runner** or trusted protected-only persistent runner with selected-workflow restriction pinned to `refs/heads/main`, access controls, network isolation and reimage policy. No untrusted PR can execute arbitrary build scripts on a persistent host.
3. Verify branch protection, required reviews for workflow/Package.swift/scripts, administrators/bypass privileges, Actions permissions (`contents: read`), checkout credential persistence, selected-runner workflow allowlist, source commit SHA, one-job-once ephemeral behavior, credential absence, and safe cache isolation.
4. Set approved variables `R1_XCODE_DEVELOPER_DIR`, `R1_SWIFT_TOOLCHAIN` and trusted enablement flag only on reviewed branch; confirm exact toolchain/SDK/ManifestAPI hashes and SwiftPM script fail-closed selection.
5. Run **one genuine clean** 31-pin normal resolution (no candidate lock), frozen lock comparison, Debug/Release 62+ tests, separate host 5+ tests with a real HTTP consumer; collect Actions run ID and artifact hash. Only then label external CI `PASS`.
6. Keep remote CI `BLOCKED` if runner restrictions cannot be enforced. Do not move default `pull_request` jobs back onto a persistent self-hosted Mac to earn a badge.

References:
- <https://docs.github.com/en/actions/reference/security/secure-use>
- <https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/manage-access>
- <https://docs.github.com/en/actions/reference/runners/self-hosted-runners>

## Release paths

### A — explicitly limited beta (maintainer choice, not approved)

Only trusted, configured template sources and names. Do not claim exact-byte runtime selection. Dynamic includes/render that use user-controlled input require separate exact host authorization of every relevant source or should not be exposed. Public docs state Vapor beta pin, tested runtime/macOS 27, TSan build blocker, CI limitations and host-policy integration requirements. No publication until this restriction, legal notices and host error policy are approved.

### B — stable, exact-identity direction (recommended)

Dedicate a separate Swift-Liquid core sprint to an exact scalar-keyed partial registry, then qualify Swift-Liquid's all-core and `liquid-spec` suites, adapt Swift-Liquid-Vapor and rerun original 62+5 native tests and ASan. End-to-end root/literal/dynamic includes and `.liquid` fallback must all be exact. External CI and platform conditions remain independent even after B.

**Control tower recommendation:** B for stable; A only if the maintainer explicitly prioritizes an earlier restricted beta. The current message requests a review/brief, not a release-policy vote, so Codex must report decisions as **PENDING** and avoid silently selecting/publishing either path.

## No-action list

Do not create remote repo, push, merge, change GitHub settings, attach runner, approve a proprietary/Apache contribution license, publish Swift Package Index, file TSan issue, modify Vapor/Swift-Liquid upstream or tag a release without explicit authorization. Preparing a tested source/CI patch and a decision record in a local worktree is authorized in R3 only within the narrow host-example scope.
