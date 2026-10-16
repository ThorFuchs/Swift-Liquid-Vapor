# R2 Gates and Stop Rules

All gates preserve the R1 shipping adapter, current semantics and frozen upstream pins by default. Changes to repository CI, documentation, tests and isolated host examples are authorized within scope. Any proposed production API change must be separately documented, evidence-backed and approved before merge.

| Gate | Work | Pass condition | Hard stop |
|---|---|---|---|
| **R2-G0** | Reconcile R1 baseline; lock and source hashes; establish trusted CI model | Verified clean commit/tree, source/lock equality and CI trust ADR | Unexplained changed pins, missing evidence or dirty upstream checkout |
| **R2-G1** | CI execution security and actual external clean run | No untrusted PR on persistent runner; real remote-run provenance, cold 31-pin lock, Debug/Release 62+ tests | Remote/runner unavailable → BLOCKED; never label a local dry-run CI PASS |
| **R2-G2** | Safe production error/HTTP/logging integration | Reviewed host middleware example and real TCP tests for framework errors, Abort/errors, structured logs and sentinel absence, with correct status treatment | Leaking secrets or losing expected cancellation/HTTP semantics |
| **R2-G3** | Unicode policy decision and docs | Maintainer-approved release policy A with strict trusted-host rules **or** independently approved upstream B programme; no false scalar-exact claims | No choice → decision BLOCKED; no silent upstream edit |
| **R2-G4** | TSan / platform disposition | Preserve one-pin evidence, optionally prepare report; qualify minimum runtime or explicitly narrow claim; ASan regression retained | TSan compile error cannot be counted as race-free, target triple cannot substitute for runtime |
| **R2-G5** | Legal, public API and release dossier | Attribution/notice checklist, distribution review, public contract reviewed, source/evidence hash audit | Missing owner/license approval prevents initial public release |
| **R2-G6** | Formal return and recommendation | Full return with exact evidence and all statuses; clear GO/HOLD branch | No tag, push, PR, package index or release without explicit permission |

## G0/G1 acceptance

- Preserve `f4e6578204ea327df48263dac6c1f309cbbe7f75` as the R1 starting checkpoint; record any merge/rebase and resulting source hashes, do not silently drop history.
- Frozen Swift-Liquid `fb81cf4ff01f1bf098ceb5fff65638b1271294e0`; Vapor `88754c79b3bb298e2ff2765b092691aae8c757b1`; 31-pin generated lock SHA `96607a33c9927fbc73932604c86343a667dd5c5aabb6783778f93566cc39394e`.
- Run source integrity and Git diff checks before code. Ensure the available Xcode and SwiftPM versions match the toolchain attestation and `Scripts/ci_r1.py` policy.
- Test the *real* workflow/security posture: PR fork event must not have access to persistent self-hosted credentials or workspace. Use protected/trusted branches or ephemeral isolation; never execute unknown code merely to validate the security gate.
- Actual remote green requires verifiable workflow run URL/ID and event, repository/commit SHA, runner identity, artifact checksums, exact commands and exits, frozen lock and tests. If no GitHub remote exists or authorization is missing, report `BLOCKED` and retain CI hardening as completed local evidence.

## G2 acceptance

- Test production release binary in `.development`, `.testing`, `.production` contexts, distinguishing compiler configuration from app environment.
- Synthetic `Authorization`, Cookie, User-Agent, principal/session, model/host-filter error messages, nested Liquid errors, missing templates and `AbortError` reason/headers; none may reach public 5xx response bytes/headers or raw exported logs. Include 401/403/404 intended classifications as separately approved safe cases; no blanket rewriting of successful/expected statuses.
- No completed `View` after cancellation, quota failure, callback failure; no prefix/suffix from intermediate output. 17-operation concurrency/isolation regression unchanged.
- Keep Liquid raw HTML output semantics and caller opt-in `| escape`; never claim HTML-safe across JS/CSS/URL contexts.
- Application policy must be adopted intentionally; do not install a default global middleware/formatter from the library.

## G3 acceptance

- Exhibit identical release-note explanation and runtime test evidence for declared `é` vs `e`+combining acute, ASCII `K` vs Kelvin sign, root/include/render dynamic selection, `.liquid` suffix precedence and trusted names.
- Candidate A cannot claim scalar-exact dynamic partial authorization. Host must strictly allowlist dynamic names under byte-/scalar-exact comparison and prevent untrusted direct/indirect name selection; no cosmetic ASCII-only validator.
- Candidate B requires separate Swift-Liquid code review/authorization and full engine/adapter requalification; keep current pinned library untouched now.

## G4/G5/G6 acceptance

- `full-address` is existing PASS and must remain PASS on unchanged code/lock; TSan one-pin reproducer stands. If toolchain changes, rerun *all* native/sanitizer/comparator gates and pin source hashes.
- No macOS 26.2 runtime claim until an actual 26.2 host/VM test produces a witness. Do not change a public minimum solely to make a test green without maintainer approval and downstream-impact review.
- Keep the true released component dependency (Vapor beta) visible: call the adapter **beta-dependent** or explicitly scoped prerelease, not stable-supported Vapor 5 without an actual stable release.
- Produce `R2_RETURN.zip` with gates, receipts, failure history, sensitive evidence redacted, legal/notice ledger, public API diff and no unqualified success.

## Default time/complexity budget decision

Prioritize G0 trust and G2 local policy work before waiting for a remote runner. On missing external prerequisites, document them and proceed to other gates; finish with an honest partial return rather than inventing or requesting code changes unrelated to the release.
