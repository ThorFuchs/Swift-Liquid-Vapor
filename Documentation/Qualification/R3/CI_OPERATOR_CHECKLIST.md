# R3 CI operator decision — EXTERNAL_CI BLOCKED

`git remote -v` is empty. No repository URL, runner group, account plan, settings or run ID is verified. The workflow remains opt-in and unchanged. A local predicate model cannot establish service-side isolation.

| Choice | Prerequisites and trade-off |
| --- | --- |
| Preferred selected-workflow ephemeral/JIT Mac | Clean one-job VM/host image; trusted workflow/ref and credentials isolated; destroy the environment, not just the runner registration. Extra provisioning cost; requires the reviewed SwiftPM/Xcode image. Separate isolated hosted/ephemeral fork checks may be planned later. |
| Restricted persistent Mac | Protected-main trusted push/dispatch only; service-side selected repository AND selected workflow/ref restrictions; dedicated account and constrained network. Residual persistence risk, so no untrusted PR builds. If restrictions cannot be demonstrated, leave runner detached/disabled. |

Owner checklist (not executed):

1. Authorize repository/visibility and verify the actual remote. Capture operator identity, account capabilities, runner group ID and policy evidence. No guessed owner/repository path.
2. Confirm selected-workflow controls actually exist on the account. GitHub Enterprise Cloud documentation specifies full owner/repository/workflow paths, fully qualified refs, and directly defined jobs. For this non-reusable workflow restrict to its reviewed `refs/heads/main`; record the reviewed commit too. Repository-only restriction or labels alone is insufficient. If the plan cannot enforce workflow access, use isolated ephemeral infrastructure or keep CI blocked. [Runner group controls](https://docs.github.com/en/enterprise-cloud%40latest/actions/how-tos/manage-runners/self-hosted-runners/manage-access)
3. Protect main and workflow/manifest/scripts via required independent review and CODEOWNERS; review admin/bypass authority. Retain `contents: read`, no secrets, no credential persistence, full action commit SHAs, run/attempt-private scratch paths. Untrusted PR approval does not isolate a host. Inspect actual action dependencies/source and evaluate the current workflow dependency-lockfile guidance separately; existing pins are not a complete action-source audit. [Secure use guidance](https://docs.github.com/en/actions/reference/security/secure-use)
4. For ephemeral/JIT, prove one job per registration and a clean wiped environment between jobs. Store diagnostic logs externally under the evidence policy. Registration removal alone does not erase compromised hardware. For persistent, prove selected-workflow service restrictions, no user credentials or sensitive network reachability, reimage/revocation procedure and safe cache isolation. [Ephemeral runner reference](https://docs.github.com/en/actions/reference/runners/self-hosted-runners)
5. After separate authorization, enable the reviewed workflow and run one real clean resolver against the frozen graph (no hand-built lock), then root and separate host Debug/Release/full suites. Capture exact toolchain hashes, source commit, generated complete 31 pins, run ID/URL, artifacts and SHA. No local warm-profile run earns external CI PASS.

The unchanged local trust model covers 90 event/ref/protection/enablement combinations, excludes PR triggers and requires protected main plus opt-in. This supports design review only. No remote action/settings change, workflow activation or remote execution occurred in R3.
