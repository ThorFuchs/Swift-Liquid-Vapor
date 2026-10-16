# LV-SX1: additive exact-identity registry — upstream proposal only

Status: ready for core review, **unimplemented and unapproved**. Target Swift-Liquid 1.3.1 `fb81cf4ff01f1bf098ceb5fff65638b1271294e0`. No upstream file changes, adapter resolver, new engine, syntax or implicit I/O are authorized by R3.

## Verified source and current behavior

`Support/ScalarKey.swift:5–10` is internal Hashable/Sendable with `string.utf8.elementsEqual` and one-byte-at-a-time hashing. `TemplateLoader.swift:5–16` instead stores `[String: ASTNode]`, tries the requested name then name + `.liquid`, ignores `relativeTo` and throws internal `templateNotFound`. `LiquidEngine.swift:190–210` checks all supplied source bytes, constructs a new renderer/budget, admits context, then bridges `templates.mapValues(\.ast)` into that loader. There are raw-source, parsed, diagnostics, metrics and combined diagnostics/metrics public entry points; changing one overload alone is insufficient.

`Rendering/Renderer+ControlFlow.swift:623–680` shares include and isolated render resolution. It first tries the token's literal spelling; on failure, it can obtain a String context variable and try again. That includes another base/suffix search. Remaining branches handle include/render `for`, bindings, aliases, isolated scope, template-path stack, preparation and authoring scope. Preserve this selection order and scope behavior; do not turn the registry change into a quoted/dynamic language redesign. Inspection metadata is not an evaluated dependency closure and must not be advertised as complete authorization.

Pinned links: [ScalarKey](https://github.com/ThorFuchs/Swift-Liquid/blob/fb81cf4ff01f1bf098ceb5fff65638b1271294e0/Sources/Liquid/Support/ScalarKey.swift), [loader](https://github.com/ThorFuchs/Swift-Liquid/blob/fb81cf4ff01f1bf098ceb5fff65638b1271294e0/Sources/Liquid/Support/TemplateLoader.swift), [engine](https://github.com/ThorFuchs/Swift-Liquid/blob/fb81cf4ff01f1bf098ceb5fff65638b1271294e0/Sources/Liquid/LiquidEngine.swift), [shared runtime](https://github.com/ThorFuchs/Swift-Liquid/blob/fb81cf4ff01f1bf098ceb5fff65638b1271294e0/Sources/Liquid/Rendering/Renderer+ControlFlow.swift).

## Proposed API and admission

Conceptual signatures, not compiled API evidence:

```swift
public struct LiquidTemplateRegistry: Sendable {
    public struct Entry: Sendable {
        public let name: String
        public let template: LiquidTemplate
        public init(name: String, template: LiquidTemplate)
    }
    public init(entries: [Entry], limits: LiquidTemplateRegistryLimits = .default) throws
    public var entries: [Entry] { get } // immutable admission order, COW view
    public func template(namedExactly name: String) -> LiquidTemplate?
}
public struct LiquidTemplateRegistryLimits: Sendable {
    public var entryCount: Int
    public var nameUTF8Bytes: Int
    public var totalNameUTF8Bytes: Int
}
// Add registry-labeled variants to parsed render, diagnostics, metrics and combined APIs.
// Required `registry:` argument avoids ambiguity with existing default `templates:`.
public func render(_ template: LiquidTemplate,
                   context: LiquidObject = [:],
                   registry: LiquidTemplateRegistry) async throws -> String
```

The core reviewer must settle public names/default numerical quotas before coding; proposed defaults: 1,024 entries, 1,024 UTF-8 bytes per name, 65,536 total name bytes. Positive checked limits; additions use subtract-before-add/overflow reporting. Empty names rejected; nonempty valid Swift Strings otherwise preserve spelling. No Unicode normalization, case folding, percent decoding, path simplification or locale operations. Slash/dot/absolute-looking names are opaque keys here; adapter traversal/source-name admission remains a separate policy. No filesystem/network resolution. Exact `.liquid` suffix remains the existing explicit convention even for names already ending in that suffix (so a further literal suffix may be tried, matching the current algorithm).

Use an ordered immutable Entry array plus `[ScalarKey: Int]` index. Distinct canonical-equivalent names coexist; byte-identical names are rejected with a new typed admission error carrying the duplicate's two input indices. No last-write-wins and no error needlessly containing template source. A failed initializer publishes nothing. Order affects enumeration/provenance only, never lookup priority. `template(namedExactly:)` is base-name-only; loader fallback is separately named/documented. Borrow/share immutable template storage; never route entries through `[String: ...]`, `Set<String>`, or dictionary `mapValues` on the exact path. Do not expose internal ScalarKey as new public API merely to ship this feature.

## Public entry-point coverage

Add required `registry:` counterparts for each existing family below, preserving its result type and recovery/timing behavior. Raw-root variants accept a compiled registry and parse only the supplied root; they do not reconstruct a source dictionary. Keep old `templates:` overloads unchanged and defaulted exactly as before.

| Family | Parsed-root variant | Raw-root variant |
| --- | --- | --- |
| Throwing output | `render(_:context:registry:) -> String` | `render(template:context:registry:syntaxMode:) -> String` |
| Recovery diagnostics | `renderWithDiagnostics(_:context:registry:) -> LiquidRenderResult` | `renderWithDiagnostics(template:context:registry:syntaxMode:) -> LiquidRenderResult` |
| Throwing metrics | `renderWithMetrics(_:context:registry:) -> LiquidMeasuredRenderResult` | `renderWithMetrics(template:context:registry:syntaxMode:) -> LiquidMeasuredRenderResult` |
| Recovery + metrics | `renderWithDiagnosticsAndMetrics(_:context:registry:) -> LiquidMeasuredRenderResult` | `renderWithDiagnosticsAndMetrics(template:context:registry:syntaxMode:) -> LiquidMeasuredRenderResult` |

Every signature remains async throws and shares one exact execution path; no registry default argument. Swift overload/source-compatibility compilation must be part of SX14. Validate requested key byte length before hashing; an overlong requested name is a terminal typed limit failure, not a missing-name fallback. If appending `.liquid` would exceed the admitted key cap, no such entry could exist: return exact missing without allocating the oversized candidate. Key scans/hashing remain bounded by the separately documented registry quota; do not claim these admission/index costs are already part of a single native cumulative allocation ledger.

## Runtime and compatibility

Make loader storage an explicit legacy/exact mode: legacy uses the existing `[String: ASTNode]`; exact uses the registry's ordered index and template ASTs. New engine overloads pass the exact registry directly into the same renderer, parser, budget and error machinery. Preserve the existing legacy dictionary overload and its canonical alias behavior, including spelling already lost by a caller's dictionary before admission. Do not silently feed legacy inputs into a now-exact loader, change default arguments, deprecate or promise recovered lost members.

Exact lookup sequence for both literal and dynamic stages:

1. Form ScalarKey from the unmodified requested String, search exact base.
2. On exact base miss, append literal ASCII `.liquid` and search that exact key.
3. If both miss, report typed missing. Only this missing category permits the existing variable-name fallback; cancellation/limit/allocation errors must propagate terminally. Existing broad catch behavior must be reviewed narrowly on the new path, with old-API compatibility explicitly tested.
4. After a hit, carry the **stored exact spelling** and AST to template-path/authoring scope, nested resolution and diagnostics. No canonical String-keyed cache, recursion set or provenance merge may reintroduce aliases. Audit all path-keyed stacks/maps and inspection de-duplication. InspectDependencies should preserve observed scalar spelling; it cannot predict evaluated dynamic selection.

All variants, bindings, include shared scope, render isolated scope, loop aliases and nested AST preparation reuse existing semantics. A registry is immutable and safely shared across renders; each invocation owns mutable renderer/context/work counters. No global registry or template cache. Reuse the existing render-step, nesting, loop, output and context work ledger. Root plus **every supplied partial source**, including unused entries and both canonical variants, is charged once per invocation against `LiquidLimits.sourceBytes`. Name-index work is separately bounded by registry admission quotas and documented; no claim of one total allocation ledger. Avoid per-render duplicate AST/source-map copies; record actual retained stages and charge any unavoidable lookup work. Caller-provided Entry arrays already exist before admission and cannot be retroactively bounded.

Check cancellation before registry traversal and periodically during bounded admission; decide whether constructor remains sync/throwing with `Task.checkCancellation` or gains an async factory. Test cancellation of an active task and pre-cancelled task; no partial registry, success View, metrics or recovered operational error. Existing diagnostics and metrics schemas must retain their native failures; add source identity in a source-compatible way only if needed, with privacy review (template names can themselves be private).

## Conformance matrix — all native engine cases PROPOSED, not run in R3

| ID | Setup and entry point | Required assertion |
| --- | --- | --- |
| SX01 | `é`/`e`+U+0301 and `K`/Kelvin declared together | Both retained, insertion order, exact bytes and distinct outputs |
| SX02 | Only one variant present, other requested | Missing for base and suffix; no alias in either direction |
| SX03 | Root downstream + literal include/render, nested two levels | Every path exact; root adapter migration separately reviewed |
| SX04 | Dynamic variable include/render; both token-name and value-name present | Preserve literal-first precedence, then exact dynamic fallback |
| SX05 | Base and suffixed keys present, Unicode variants, doubled suffix | Exact base wins; exact suffix only on miss; no normalized hit |
| SX06 | Byte-identical duplicate vs canonical-only duplicate | Typed deterministic rejection vs two retained entries; no partial publish |
| SX07 | Empty, huge, boundary-count/bytes, Int overflow candidates | Checked limits before index growth; no traps/unbounded copy |
| SX08 | Case, slash, `..`, absolute-looking, percent-spelled keys | Opaque core identity; adapter keeps its own restrictions; no I/O |
| SX09 | include/render bindings, `with`, `for`, aliases, missing names | Existing scope/isolation/loop semantics and native error categories |
| SX10 | Cancellation before/during admission, nested render suspended | Terminal cancellation, no partial output/diagnostic recovery |
| SX11 | Unused sources, aliases, exact byte-count limit +/-1, depth/steps/output | Same per-invocation accounting; both variants charged; typed failures |
| SX12 | 16 concurrent renders sharing immutable registry | No cross-request mutable state, correct exact outputs and failures |
| SX13 | Inspection/authoring/metrics/diagnostics across every new overload | Exact provenance and spelling; no merged canonical name or false dynamic-closure claim |
| SX14 | Existing dictionary/raw-source overloads | Source compatibility and historical canonical alias behavior retained |
| SX15 | Swift-Liquid Golden Liquid, authored compatibility, Ruby/date, current liquid-spec | Record actual pinned corpora/counts; no inherited counts or expected-output weakening |
| SX16 | Future downstream migration and all original adapter suites | Separate pin-upgrade approval, all root/literal/dynamic paths qualified, original 62+ host suites re-run |

## R3 executed evidence and authorization boundary

The supplied standalone `Reference/ExactNameProbe.swift` was compiled/run with the reviewed native Swift 6.4/Xcode SDK. Three checks pass: two canonical-equality/exact-key distinctions and suffix lookup. It imports neither Liquid nor Vapor and proves only Swift collection behavior. R1/R2 archives retain actual engine alias counterexamples; those are historical engine receipts. None of SX01–SX16 is an executed new registry implementation test. See `logs/R3/EXACT_NAME_PROBE.json` for exact commands, binary/toolchain and source hash.

Recommend B for stable. Owner-approved A may allow an earlier trusted-name restricted beta with explicit alias limitations. No owner naming choice or upstream implementation permission exists. Stop at this RFC until a separate Swift-Liquid sprint is authorized.
