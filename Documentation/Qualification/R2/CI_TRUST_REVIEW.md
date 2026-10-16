# R2 CI trust review — 16 October 2026

Local hardening complete; **external CI BLOCKED**. `git remote -v` is empty.
No repository, runner, credentials, branch rules or Actions settings were created
or changed. No remote run ID exists. A local predicate test is not a GitHub run.

| Event/ref | Persistent runner eligibility in the proposed workflow |
|---|---|
| Any fork or same-repository PR | No trigger; predicate also rejects PR event types |
| `pull_request_target`, workflow-run, contributor branch | Rejected |
| Push to protected `main` | Requires operator `R2_TRUSTED_RUNNER_ENABLED=true` |
| Maintainer dispatch on protected `main` | Same requirements; dispatch on other refs rejected |
| Missing opt-in or unprotected `main` | Rejected before runner assignment |

`Scripts/verify_r2_ci.py` parses the actual YAML with PyYAML 6.0.3 and evaluates
90 event/ref/protection/opt-in combinations. It verifies immutable action SHAs,
read-only permissions, no inherited persisted checkout credentials, exact event
SHA checkout and independent run/attempt paths. The repaired local expression
parser failure is retained. This test models the job predicate; it does not
attest GitHub branch protection, runner labels, admin rights or host isolation.

The token is explicitly `contents: read`; other token permissions are unset.
Checkout uses `persist-credentials: false`. No repository secrets are referenced,
no cache action is used, and no PR/PR-target trigger exists. Run-specific checkout,
scratch/cache/configuration/security/module-cache paths prevent accidental reuse
between jobs. Serialized native operations, disk reserve and timeout remain in
`ci_r1.py`. A persistent host still has ambient trust: path separation and approval
do not sandbox malicious source, dependencies or build plugins.

Before activation the operator must verify all main commit authors and CODEOWNERS
review of workflows/scripts/manifests; protect main including bypass privileges;
restrict runner group access to this repository/workflow; use a dedicated
unprivileged account with no developer credentials, unrelated workspaces or
production connectivity; restrict outbound network; verify runner labels and
exact toolchain hashes; provide Python/PyYAML 6.0.3; define cleanup/retention and
compromise/reimage procedures. These are **unexecuted external prerequisites**.
Fork checks need separately reviewed hosted or disposable ephemeral isolation;
no such job or runner was provisioned. A maintainer click alone is insufficient.

In particular, a contributor can propose a different workflow that restores a PR
trigger or removes its guard. The source-level predicate cannot constrain that
modified workflow. Activation therefore also requires an externally enforced
runner-group selected-workflow restriction pinned to the trusted main ref (or
equivalent stronger service-side isolation), with no write access for untrusted
actors and no broad fallback runner group. Verify the account/plan can enforce
this before attaching a persistent runner. If that restriction is unavailable,
keep the runner detached/disabled and use a separately reviewed ephemeral design.
No claim is made that YAML alone prevents every changed-workflow attack.

Action pin policy: immutable 40-character commits, origin/release verification,
change review and bounded requalification for updates; never auto-update. R2
verified official release/commit linkage for checkout v4.2.2
`11bd71901bbe5b1630ceea73d27597364c9af683` and upload-artifact v4.6.2
`ea165f8d65b6e75b540449e92b4886f43607fa02`. This is not a full action-source audit
or a claim these are the newest releases. No Swift dependency pins changed.

Primary references: [GitHub secure use](https://docs.github.com/en/actions/reference/security/secure-use),
[checkout release](https://github.com/actions/checkout/releases/tag/v4.2.2),
[checkout commit](https://github.com/actions/checkout/commit/11bd71901bbe5b1630ceea73d27597364c9af683),
[artifact release](https://github.com/actions/upload-artifact/releases/tag/v4.6.2),
[artifact commit](https://github.com/actions/upload-artifact/commit/ea165f8d65b6e75b540449e92b4886f43607fa02).

The existing cold-resolver/frozen-lock check remains mandatory on an eventual
external runner. Local R1 already demonstrated it; R2 does not churn the root
graph to simulate external CI. Negative local missing/unknown toolchain inputs
are rejected before a SwiftPM operation starts.

R2 also pins the reviewed R1 compiler driver, release Swift/SwiftPM binaries,
SDK settings, ManifestAPI/PluginAPI libraries, Xcode build and arm64 architecture
in SUPPORTED_TOOLCHAIN.json. A different valid Xcode merely reporting Swift 6.4
is refused. These are the existing R1 attested bytes, not a newly blessed local
toolchain. Install paths remain operator-selected and checked for containment.
All accepted R2 attestation values are compared to that same policy by the final
evidence validator; no unexpected runner is auto-repinned to make it pass.

The proposed trusted workflow also resolves and runs the standalone host policy
consumer in Debug/Release with a separate private profile. Consumer comparison
ignores only its legitimate originHash difference: all 31 complete pin records,
including locations, must equal root. The root cold comparison still requires
the complete generated lock. These remote steps remain NOT_EXECUTED here.
