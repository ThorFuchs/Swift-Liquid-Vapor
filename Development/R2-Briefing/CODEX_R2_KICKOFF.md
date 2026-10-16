# Codex Execution Brief — Swift-Liquid-Vapor R2

**Task:** close the **release policy and external qualification gaps** identified by R1. Do not implement more Liquid features. Preserve the proven Vapor 5 integration and record every remaining exception honestly.

## Input and immutable baseline

- Existing Swift-Liquid-Vapor checkout, branch `codex/r1-release-hardening` at `f4e6578204ea327df48263dac6c1f309cbbe7f75`.
- Accepted O0.5 checkpoint `c1fea23150a9e82ee935db1b64f480be76ebb646`.
- Original R1 return `Swift-Liquid-Vapor-R1-Final-2026-10-16.zip`, SHA-256 `8d8fc66ce2ecb36e5d535ed25958ce80d6be702258514be5a05beb3dbaee9c64`.
- Frozen direct dependencies: Swift-Liquid `fb81cf4ff01f1bf098ceb5fff65638b1271294e0` and Vapor `88754c79b3bb298e2ff2765b092691aae8c757b1`; 31-pin lock `96607a33c9927fbc73932604c86343a667dd5c5aabb6783778f93566cc39394e`.

## Read first

`README.md`, `REVIEW.md`, `GATES.md`, `CI_TRUST_AND_REPRODUCIBILITY.md`, `PRODUCTION_ERROR_POLICY.md`, `UNICODE_NAME_POLICY.md`, `TSAN_AND_PLATFORM.md`, `RELEASE_DECISION.md`, `RETURN_CONTRACT.md` and `Fixtures/R2_QUALIFICATION_CASES.json` from this packet, plus the existing checkout's `AGENTS.md` and `Documentation/Architecture/CONSTITUTION.md`.

## Work order

1. **R2-G0:** record status, refs, source hashes, clean Git tree and lock; confirm no `Sources/LiquidVapor` edits are needed. Create separate R2 branch from R1; preserve original. Run `git diff --check`. Record current external remote; do not invent one.
2. **R2-G1:** fix the proposed CI workflow's trust model *before turning on a public PR trigger*. Default to trusted protected push/maintainer dispatch for persistent self-hosted runner; optionally plan isolated/hosted fork PR checks. Explicit least-privilege token and action pin policy. Execute remote CI only if a trusted remote and runner exist with authorization; capture real run receipts. Local reproducibility is already proven, so avoid meaningless graph churn. Never alter pins automatically.
3. **R2-G2:** build a standalone, host-owned production error/log policy example and real TCP tests across compiler configuration/environment combinations with synthetic sentinels. Prevent private bodies/headers/logs and partial success; retain proper authentication/4xx mappings and cancellation semantics. Do **not** silently install middleware into the `LiquidVapor` library. Avoid hardcoding error messages as the only security mechanism.
4. **R2-G3:** publish the Unicode name A/B *decision document*, with demonstrated runtime alias counterexamples and exact-byte allowlist guidance. Recommend scalar-exact upstream B for future stable release; A only if a user-approved restricted-name beta is desired. No Swift-Liquid upstream edits without separately explicit approval. No unproven strictness feature.
5. **R2-G4:** maintain ASan qualification, deliver a clean TSan compiler/Collections issue draft with no paths/secrets, and attempt macOS 26.2 runtime only if genuinely available. Toolchain/pin changes are separate review gates. Do not call a blocked sanitizer PASS or transfer macOS 27 runtime results to 26.2.
6. **R2-G5:** finish contribution/NOTICE/Apache-MIT and clean-consumer audit, public documentation, evidence packaging policy and a **decision-ready** release dossier. No initial publication until maintainer signs off.
7. **R2-G6:** provide a single final return ZIP with the matrix and logs in `RETURN_CONTRACT.md`, including failed/stalled commands, source/lock integrity, any unexecuted external prerequisites, and a concise GO/HOLD recommendation.

## Absolute stop rules

- No remote repo create, push, merge, PR, tag, release, license change or GitHub Actions settings mutation without user approval.
- No changes to `ThorFuchs/Swift-Liquid` or `vapor/vapor` source. No pinned graph upgrade, substitute `AnyCodable`, Foundation JSON roundtrips or new Liquid syntax.
- No global mutable logger/configuration added to the adapter; no automatic request injection, file I/O, template cache, streaming or new feature product.
- No PR from an untrusted fork on a persistent self-hosted runner. A CI workflow is **not safe** merely because it compiles or a maintainer clicks approval.
- No false confidence: the shipped engine is raw-HTML-by-default, per Liquid; a generic HTML escape wrapper changes language behavior. The host decides rendering context and error policy.
- No workaround to obtain a TSan pass by disabling sanitizer, changing dependency graph without authorization, or removing concurrency tests.
- Do not claim remote CI if no actual run ID, 26.2 runtime if no host, or exact Unicode identity without an upstream registry.

## Good next report

A strong R2 return may legitimately say: `R2-G0 PASS; G1 CI workflow hardened locally, external CI BLOCKED (no remote); G2 PASS host example with tests; G3 PENDING owner choice; G4 ASan PASS, TSan BLOCKED with issue draft; 26.2 NOT_EXECUTED; G5 decision-ready; public release HOLD.` That is better than trying to force every box green through relaxed tests or unsupported substitutions.
