# RFC LV-SX1 — Exact Scalar-Identity Partial Registry in Swift-Liquid

**Status:** Architecture proposal, **not approved or implemented** in Swift-Liquid.
**Upstream:** [`ThorFuchs/Swift-Liquid`](https://github.com/ThorFuchs/Swift-Liquid), release 1.3.1 SHA `fb81cf4ff01f1bf098ceb5fff65638b1271294e0`.
**Prepared for:** a separate Swift-Liquid core review/implementation lane, not automatic edits from Swift-Liquid-Vapor Codex.

## 1. Problem: exact keys elsewhere, canonical equivalence for templates

The existing internal `Sources/Liquid/Support/ScalarKey.swift` defines:

```swift
internal struct ScalarKey: Hashable, Sendable {
    let string: String
    static func == (lhs: Self, rhs: Self) -> Bool {
        lhs.string.utf8.elementsEqual(rhs.string.utf8)
    }
    func hash(into hasher: inout Hasher) {
        for byte in string.utf8 { hasher.combine(byte) }
    }
}
```

This exact scalar identity already governs Liquid object keys, runtime variables and filter registration. But `Sources/Liquid/Support/TemplateLoader.swift` currently owns `let templates: [String: ASTNode]`, with `templates[path]` and `templates[path + ".liquid"]` lookup. `LiquidEngine.render` (line ~80) receives `[String: LiquidTemplate]` and `Renderer` constructs `TemplateLoader(templates: templates.mapValues(\.ast))` (line ~198). Ordinary Swift `String` equality/dictionary lookup may equate canonically equivalent Unicode sequences.

Concrete counterexamples verified by R1 tests: `"é"` (U+00E9) versus `"e\u{301}"` and `"K"` versus U+212A Kelvin sign. The Vapor adapter currently rejects ambiguous declarations but still resolves certain differently spelled requested names through the dictionary. An *ASCII-only declaration* rule does not reject all canonically equivalent non-ASCII requests (Kelvin sign). This is a **real exact identity gap** compared with Swift-Liquid's strict object-key policy.

## 2. Proposed additive public API (conceptual, not compiled)

```swift
public struct LiquidTemplateRegistry: Sendable {
    public struct Entry: Sendable {
        public let name: String
        public let template: LiquidTemplate
        public init(_ name: String, _ template: LiquidTemplate) {
            self.name = name
            self.template = template
        }
    }

    // Finite checked admission; exact UTF-8 scalar spelling; insertion order.
    public init(_ entries: [Entry], limits: LiquidLimits = .default) throws
    public func template(named name: String) -> LiquidTemplate?
}

public extension LiquidEngine {
    func render(
        _ template: LiquidTemplate,
        context: LiquidObject = [:],
        registry: LiquidTemplateRegistry
    ) async throws -> String
}
```

Names are *identities*, not file paths or authorization tokens. A registry can optionally enforce source/name quotas but must not implicitly open a filesystem or remote URL. No canonical Unicode rewriting is permitted. Exact duplicates must be rejected according to one deterministic policy and tested; canonical-equivalent but scalar-distinct keys can coexist. The `.liquid` suffix fallback must be exactly specified (exact name first, suffixed name second) without collapsing distinct names.

### Internal implementation candidate

- Reuse or generalize the existing **internal** `ScalarKey` to key `TemplateLoader` storage as `[ScalarKey: ASTNode]`, with a deterministic ordered-entry list if source order or diagnostics require it. Avoid passing through `[String: ...]` at any point in the *new* registry's admission or lookup path.
- Add a source-compatible **new overload** accepting `LiquidTemplateRegistry`. It should reuse the existing parser, AST, renderer, failure and work-meter implementations; `include`, `render`, literal and dynamic paths must call the same scalar-exact loader.
- The legacy `[String: LiquidTemplate]` overload remains source-compatible and preserves its historical canonical-equivalent behavior or receives a separately reviewed migration policy. Do not claim it is scalar-exact; the original Swift Dictionary may already have coalesced different spellings *before* engine admission.
- Source-byte, depth, loop and render-work quotas remain **one per invocation** under native `LiquidLimits`. Registry admission must be checked and bounded, not merely a lookup wrapper with an unbounded internal copy. Cancel promptly; operational errors never turn into recoverable missing templates.
- On a missing exact requested name, return a typed missing-template error. Do not silently search by canonical normalization, Swift locale, percent-decoding, filesystem path resolution, case-folding, or arbitrary suffix heuristics beyond the documented `.liquid` convention.
- For downstream LiquidVapor, replace its compiled `[String: LiquidTemplate]` map only after upstream qualifies a new registry and the adapter verifies source naming, aliases, concurrent use and rendering. Keep Vapor adapter's public source initializer compatible unless reviewed.

## 3. Acceptance matrix

| ID | Test | Expected new exact registry semantics |
| --- | --- | --- |
| SX-01 | `é` versus `e\u{301}` declarations | Both retained as different keys |
| SX-02 | ASCII `K` versus Kelvin `K` | Both retained as different keys |
| SX-03 | Lookup only one variant when only the other is stored | Typed *not found*, no canonical alias |
| SX-04 | Static `{% include 'é' %}` and `{% render 'é' %}` | Exact match only, with correct distinct branch resolution |
| SX-05 | Dynamic `{% include selected %}` / `{% render selected %}` | Scalar-exact name selection even with user-supplied context |
| SX-06 | `.liquid` suffix fallback | Exact base then exact suffixed key, no cross-form alias |
| SX-07 | Two declarations with identical decoded scalar spelling | Checked duplicate rejection; no last-write-wins |
| SX-08 | Ordinary ASCII names, nested dirs and legacy maps | All historical Golden Liquid/reference tests remain unchanged |
| SX-09 | Missing reference and finite limits | Same native failure category, no disk/network fallback |
| SX-10 | 16 concurrent renders with immutable registry | Deterministic independent state and exact lookup |
| SX-11 | `inspectDependencies` vs actual render | Inspection returns exact names and no false normalized equivalence |
| SX-12 | Canonical-equivalent lookup via legacy dictionary overload | Historical legacy behavior explicitly tested or separately changed under reviewed migration |

## 4. Conformance and release gates

- No syntax changes, new tags, HTML escaping change, new default filters or parser-mode changes.
- Run Golden Liquid **1,098**, authored compatibility and pinned Ruby date/reference suites, current `liquid-spec` train, on the same source revision where possible; do not assume 1,098 cases alone prove all new exact-name paths.
- Counterexamples must cover both **outer root lookup in LiquidVapor** and **nested include/render inside the Swift-Liquid core**, including variants with suffix ambiguity and Unicode canonical aliases.
- Preserve current `LiquidTemplate` `Sendable` and immutable source; no global cache or registry.
- Keep exact public/source ABI contract additive; migration guides for clients using `[String: LiquidTemplate]` with canonical-alias names.
- Record actual work/retention, cancellation, tree/hash algorithm correctness and source map provenance.

## 5. Decision / ownership

Recommend this as **B — stable release direction**. An owner-approved **A — trusted-template beta** may precede it with explicit limitation and no claim of scalar-exact authorization. There is no user approval yet to edit Swift-Liquid's own repository from the Vapor workstream. Issue a separate Codex packet and review before implementation/merge. Any new public registry product belongs to **Swift-Liquid**, not a shadow resolver inside the Vapor adapter.
