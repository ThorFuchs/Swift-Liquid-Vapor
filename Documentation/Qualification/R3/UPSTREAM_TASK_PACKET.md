# Conditional Separate Upstream Sprint — Swift-Liquid Exact Partial Registry

**Prepared now; do not execute source edits without explicit maintainer authorization.** This task belongs to the **Swift-Liquid core** worktree, not to the currently qualified `Swift-Liquid-Vapor` adapter branch.

## Mandate after approval

Add one scalar-exact partial-name registry API to Swift-Liquid using existing internal `ScalarKey` infrastructure. Preserve the current Shopify-core language, immutable template parser, same rendering semantics and source compatibility for existing `[String: LiquidTemplate]` APIs. Prove exact identity for both literal and dynamic `include` and `render` and `.liquid` suffix fallback; update the Vapor adapter *only after* the new core API has passed its own acceptance gates.

## Gate U0 — Source/branch reconciliation

Check live Swift-Liquid HEAD, active LQ1/LQ2 worktrees, release tag 1.3.1 SHA `fb81cf4ff01f1bf098ceb5fff65638b1271294e0`, public API/Golden Liquid reference pins, and current partial lookup source. Resolve source conflicts without overwriting active changes. Create isolated feature branch only under maintainer approval.

## Gate U1 — Typed exact-name model

Design `LiquidTemplateRegistry` (or a less public equivalent) with source-ordered checked entries and `[ScalarKey: LiquidTemplate]` identity. Use existing `ScalarKey` exact UTF-8 hashing/equality. Avoid converting registry to `[String: LiquidTemplate]` before loader admission. Review duplicate policy, aliases/suffix, key length, depth/work budgets and cancellation.

## Gate U2 — Every runtime resolution site

Find *all* entry points for `include`, isolated `render`, literal/dynamic lookup, nested bundle traversal and prepared AST partial loading. `TemplateLoader` currently stores `[String: ASTNode]` and checks ordinary dictionary indexing. Ensure the new exact registry flows to every site and reuses the same validator/runtime rules; no internal shadow resolver using normalizing `String` remains for the new overload.

## Gate U3 — Strict regression corpus

Prove `é` vs `e\u{301}` and `K` vs `K` as coexisting registry entries, exact hits and cross-spelling misses, including literal+dynamic nested include/render and fallback. Verify duplicates, empty/malformed names, missing partials, cancellation, exact resource charges, provenance and 16 concurrent renders. Keep old dictionary API behavior explicitly tested/documented. Run Golden Liquid, authored compatibility, Ruby/date suites and in-flight liquid-spec requirements. Do not change expected fixtures just to increase pass percentage.

## Gate U4 — API, docs and Vapor integration contract

Publish minimal DocC/README migration guide: use exact registry when name identity matters, preserve old maps as legacy source compatible APIs, no implicit file/network access. Prepare a small downstream `LiquidVaporTemplates` bridge change (not applied until separately reviewed). Document whether preserving exact identities increases transient retention and how quotas are charged.

## Gate U5 — Return only, no release

Return full diff, source/parent SHAs, Swift6.4 commands, conformance receipts, failure cases, public API compatibility, source identity tests, resource/cancellation proof, and downstream Vapor migration proposal. No push, merge, release/tag or production dependency upgrade absent further approval.

**Safety rule:** Do not claim exact template-name identity by restricting declarations to ASCII; a differently normalized runtime lookup can still select them (`K` / Kelvin). Only an exact-scalar registry applied at every lookup boundary can support a general exact-identity contract.

## R3 source-reviewed refinements

Use the adjacent `SCALAR_EXACT_UPSTREAM_RFC.md` as the detailed implementation proposal, including explicit legacy/exact loader modes, registry admission limits, literal-first variable fallback, all diagnostics/metrics overloads, stored-spelling provenance and SX01–SX16. Numerical admission defaults require core-owner review. Supplied probe output is language/collection evidence only. Do not treat it as any engine SX test PASS. Begin only after a fresh explicit authorization in the Swift-Liquid worktree, reconcile any concurrent core work, and preserve frozen source/pins until a reviewed upgrade gate. This packet is preparation, not a dispatch to another Codex thread or permission to file an issue/PR.
