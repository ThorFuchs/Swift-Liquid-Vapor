# Conditional operator handoff — CI_BLOCKED

No adapter remote or approved runner exists. No new local 90-case surrogate run is performed. The immutable R3 model/pinned workflow supports local inspection only; it cannot establish service-side security. The workflow itself is unchanged.

After separate explicit authorization, the operator must:

1. Verify actual repository owner/visibility and account runner-group capabilities. Prefer a clean selected-workflow ephemeral/JIT worker; prove one job per registration AND environment wipe. A protected-main persistent worker has residual persistence risk and must exclude untrusted PR code.
2. Capture selected repository AND selected full workflow/ref restrictions at the service, protecting main, workflow/manifests/scripts and admin/bypass privileges. Labels, YAML predicates or a maintainer approval click alone do not isolate a persistent Mac. If unavailable, leave detached/disabled.
3. Review exact SwiftPM/Xcode/compiler/SDK/ManifestAPI image hashes, disk quota and private per-run scratch/cache paths. Keep contents:read, no secrets, persist-credentials:false, reviewed full action SHAs; audit action dependencies. No arbitrary fork checkout on persistent infrastructure.
4. Perform one genuine cold normal resolve on the authorized runner, compare all complete 31 pins and origin hash, then root and separate host Debug/Release suites on that exact source/ref/lock. Capture actual run ID/URL, toolchain, exits, test-function counts and artifacts; requalify ASan after relevant changes.
5. Obtain separate release permission. Otherwise retain CI_BLOCKED and null run URL; no remote creation, enrollment, settings mutation, push/PR/workflow dispatch or publication from R4.

Retained primary guidance: [secure use](https://docs.github.com/en/actions/reference/security/secure-use), [selected workflow access](https://docs.github.com/en/enterprise-cloud%40latest/actions/how-tos/manage-runners/self-hosted-runners/manage-access), [ephemeral runner reference](https://docs.github.com/en/actions/reference/runners/self-hosted-runners). These are operator design sources already reviewed in R3, not evidence that any control has been provisioned here.
