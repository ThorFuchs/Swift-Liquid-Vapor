# R2 Maintainer Decision Sheet — RELEASE HOLD until approved

**No decision here constitutes authorization to merge, push, tag, publish to Swift Package Index, or distribute binaries.** Codex should fill the checkboxes with verifiable evidence and submit them for explicit maintainer approval.

## Path choices

| Issue | Preferred stable direction | Limited beta path | Status at R1 |
|---|---|---|---|
| Template-name identity | B: scalar-exact upstream registry | A: trusted-name limitation, disclosed & approved | `DECISION_PENDING` |
| HTTP error policy | Host-owned redaction, safe headers/logs and status contract | Explicit trusted-host guidance + reviewed host example | `PARTIAL`, example only |
| Remote CI | Real protected, trusted runner with pinned toolchain and green tests | Locally qualified prerelease explicitly labeled local-only, **not full CI-qualified** | `BLOCKED` |
| Full TSan | New compatible toolchain/dependency path + full regression | Explicit compiler-transitive blocker/waiver with scope and expiration | `BLOCKED` before tests |
| macOS minimum | Real runtime test on 26.2 host/VM | State compile/deployment-only; runtime qualified on 27.0 | `NOT_EXECUTED` |
| License/public API | Copyright and NOTICE chain approved; baseline diff | No public release until review | `PENDING` |

## Go / hold ladder

**Engineering checkpoint (currently permitted):** all qualified source lines, fixture hashes and existing Debug/Release/ASan evidence preserved; Codex may continue bounded R2 research and local tests.

**Private candidate for controlled review:** complete source snapshot, documented sanitizer/platform gaps, approved host policy and exact pins; reviewer may inspect or run privately, no public claims.

**Public beta candidate:** remote trust model and reproducible build green or explicit maintainer-approved evidence exception, public errors/log contract published, naming A/B policy signed, license/NOTICE approved, limitations called out in release notes. Requires separate explicit publication command.

**Stable/GA candidate:** full qualified core/supported features, scalar-exact runtime identity if claimed, tested declared runtime minimum, resolved or formally approved TSan exception, independent consumer and security sign-off. No change to claims without evidence.

## Owner approvals needed

- Repository visibility and remote creation; credentials/runner availability and trust rules.
- Whether A restricted beta or B upstream exact registry is the desired release target.
- Host production middleware/error/logging policy and documentation.
- TSan external report and/or separately qualified upstream/toolchain upgrade.
- Copyright holder, Apache-2.0 contribution terms, MIT/Apache notice distribution and publication.
- Minimum platform/runtime support statement and final release naming/version.

When any are missing, Codex should return a **decision-ready blocker table** instead of making policy for the owner. Do not ask repeated questions for already approved decisions.
