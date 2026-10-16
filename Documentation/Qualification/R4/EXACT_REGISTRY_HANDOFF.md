# Conditional exact registry and downstream API design

**Design only.** This R4 request does not authorize U-series implementation, prototype runtime code, upstream edits, or adapter re-pin. The included Conditional-Swift-Liquid brief and 16 SX cases retain NOT_AUTHORIZED/NOT_RUN. The R3 RFC remains source-pinned to Swift-Liquid 1.3.1; R4 adds live-main reconciliation and a separate exact root representation.

## Source authority and conflict review

Pinned engine is `fb81cf4ff01f1bf098ceb5fff65638b1271294e0`; advertised remote main, read using `git ls-remote` without fetch/ref update, was `1c37b11f1487453772aaae9e6be0cfd75ab2af01`. Six reviewed API/loader/inspection/budget files match the pin at that main, while Renderer and its new ImmediateTemplates file differ. The immediate evaluator accepts only small text/raw/variable/echo roots; include/render nodes fall through to the general evaluator. Future registry work must still preserve that fast path's admission/cancellation/output behavior rather than replacing the renderer.

LQ1-R2 `2b64383` has unmerged parser/AST/cycle-counter and renderer changes; its output-budget cancellation checkpoint differs from the accepted pin/main. LQ1 isolated `60afd22` and local main/LQ1 `aeecc4f` also differ from current remote main. Five worktrees were clean at observation, not permanently reserved. No LQ2-named branch was observed; owner confirmation of all concurrent work remains mandatory. Exact source hashes, worktree heads and changed-file inventory are in UPSTREAM_RECONCILIATION.json. Never silently rebase, cherry-pick, overwrite or select that old local main as a new upstream base.

## Upstream additive API and every affected rendering family

Keep legacy `templates:` APIs/defaults and canonical dictionary behavior unchanged. A new ordered Entry initializer retains scalar-distinct names before any dictionary can coalesce them. Internal ScalarKey stays internal; use exact UTF-8 equality/hash, immutable entries plus private index. Reject byte-identical duplicates deterministically; canonical-distinct keys coexist. Guard entry count, name/query bytes, total bytes, overflow and cancellation before growth/hash/suffix allocation. Carry stored spelling through loader, template-path metadata, provenance and any cycle/cache identity. Names are opaque core in-memory identifiers, not I/O authorization.

Each new method requires `registry:` (no default/ambiguity). Parsed variants take LiquidTemplate and LiquidObject; raw variants take root String, LiquidObject and syntaxMode and parse only the root while sharing the compiled registry.

| Existing family at pin/main | Existing partial input | New required-label counterpart | Semantics to preserve |
| --- | --- | --- | --- |
| render(template:context:templates:syntaxMode:) | [String:String] | render(template:context:registry:syntaxMode:) -> String | Throwing parse/render; no partial success |
| render(_:context:templates:) | [String:LiquidTemplate] | render(_:context:registry:) -> String | Parsed root, throwing output |
| renderWithDiagnostics(template:context:templates:syntaxMode:) | [String:String] | renderWithDiagnostics(template:context:registry:syntaxMode:) -> LiquidRenderResult | Same recoverable diagnostics, terminal operational failures |
| renderWithDiagnostics(_:context:templates:) | [String:LiquidTemplate] | renderWithDiagnostics(_:context:registry:) -> LiquidRenderResult | Same parsed mode/recovery/error priority |
| renderWithMetrics(template:context:templates:syntaxMode:) | [String:String] | renderWithMetrics(template:context:registry:syntaxMode:) -> LiquidMeasuredRenderResult | Same timing/parse/source/work metrics, throwing failure |
| renderWithMetrics(_:context:templates:) | [String:LiquidTemplate] | renderWithMetrics(_:context:registry:) -> LiquidMeasuredRenderResult | Same parsed metrics and output admission |
| renderWithDiagnosticsAndMetrics(template:context:templates:syntaxMode:) | [String:String] | renderWithDiagnosticsAndMetrics(template:context:registry:syntaxMode:) -> LiquidMeasuredRenderResult | Same recovery plus measurement |
| renderWithDiagnosticsAndMetrics(_:context:templates:) | [String:LiquidTemplate] | renderWithDiagnosticsAndMetrics(_:context:registry:) -> LiquidMeasuredRenderResult | Same diagnostics/metrics result, terminal cancellation/limits |

All are async throws. inspect(template:syntaxMode:) and inspect(_:) remain lexical inspection APIs; literalPartialNames does not authorize evaluated dynamic names. No new syntax, escaping dialect, LiquidCodable, loader, cache, projection or package product is proposed.

The one exact loader dispatch must preserve literal-token base hit, then literal suffix, then existing String-variable fallback on genuine missing only. Dynamic base/suffix lookup is exact too. Do not turn cancellation/limits/host errors into missing. Preserve include shared scope, render isolated scope, bindings/for/aliases, diagnostic recovery priorities, and all native budget charges. No String-keyed intermediate map/set or canonical equality on the exact identity path; never recover names already coalesced by a caller's legacy dictionary.

## Separate downstream exact root AND partial bundle

Current public `LiquidVaporTemplates.compiled` is [String:LiquidTemplate]; `template(named:)` checks that canonical map then suffix. Both current renderer entry points pass the same map into parsed engine render. A new core partial overload alone cannot change the root selection.

Propose additive `LiquidVaporExactTemplates` and a corresponding `LiquidVaporExactRenderer` **within the existing LiquidVapor product**, subject to a separate API ADR. This avoids changing or fabricating the existing renderer's public `templates: LiquidVaporTemplates` property. Do not force an exact bundle through that legacy property, synthesize a lossy compatibility dictionary, silently change defaults, or add an adapter-only strict flag.

The new bundle would own ordered (original name, parsed LiquidTemplate) entries, a private exact UTF-8 name-to-index map, and the upstream immutable exact registry built directly from the same entries/templates. Storage remains Sendable/immutable and shared; render state remains per invocation. Parse/admit in caller order; reuse explicit UTF-8 source validity and host name restrictions (no absolute/traversal/empty components/backslash/NUL), separated from identity. Exact duplicate detection uses raw UTF-8, not Set<String> or String equality. New exact mode may admit canonical variants and both `a` and `a.liquid`; exact base wins and suffix is tried only after an exact miss. Legacy API retains its existing declaration-alias rejection and canonical runtime limitation.

Root requests must check syntax and byte limit before hashing, perform exact base lookup then bounded exact ASCII `.liquid` append, and return the stored exact spelling/template. A root-only allowlist must not be presented as nested authorization. Nested resolution receives only the upstream exact registry; no fallback to legacy `templates:`.

| Current downstream site | Future additive exact site after approval |
| --- | --- |
| LiquidVaporRenderer.render(name, Encodable) -> template(named:) -> encoder -> engine.render(parsed,context:,templates:) | Exact renderer root lookup -> unchanged checked encoder -> engine.render(parsed,context:,registry:) |
| LiquidVaporRenderer.renderLiquid(name,context:) -> template(named:) -> engine.render(parsed,context:,templates:) | Exact renderer root lookup -> same LiquidObject -> engine.render(parsed,context:,registry:) |
| for(Request) | Same immutable self, no implicit request projection |
| finalizeView(String) | Same cancellation before Data and after Data; no View on error |

Retain whole-bundle source admission, including unused entries and selected root counted separately; preserve total+longest source reserve instead of removing a duplicate charge as an optimization. Both canonical variants count independently. Name admission/index buffers, model encoder, engine source/context/output budgets and String/Data stages remain separate, not a cumulative RSS cap. Check cancellation before registry work, during admission and before/after rendering/output conversion. Native adapter admission failures, Liquid operational errors, recovery diagnostics, metrics and host HTTP policy remain distinct. No error swallowing, generic headers or implicit HTML escaping.

## Conditional qualification, not current PASS

U0–U5 must qualify all eight new and eight old render overloads, parse/recovery/error ordering, exact Unicode/coexistence/base/suffix/literal/dynamic/nested scope, checked resource and suspended cancellation paths, 16 shared-registry invocations, and current pinned core corpora. Compile external consumer snippets and inventory public symbols; counts/revisions come from actual runs.

Only after core acceptance and explicit pin approval may D0/D1 implement the additive root/partial bridge, rerun all original root 62 and host six test functions in Debug/Release/full ASan, add exact root/nested/concurrent cases, validate the generated lock and independent native consumer. Existing counts do not transfer across a new engine commit. Full TSan/minimum-runtime/CI/legal exceptions remain independent. No core or adapter implementation, merge/tag/publication or new exact-name qualification occurs in R4.
