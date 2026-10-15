# Template source, identity and preparation contracts

`LiquidVaporTemplates` is an immutable in-memory bundle of parsed `LiquidTemplate` objects. It accepts `[Source(name,text)]` rather than invoking disk scans, network fetches, databases or implicit search paths.

- Root lookup: exact name first, then suffix `.liquid` if exact isn't found, reflecting Swift-Liquid's partial lookup convention.
- Names: at most `maxNameUTF8Bytes` (default 1,024) per name, with finite `maxTemplates` (default 512). Nonempty, relative slash-separated components. Reject absolute leading `/`, NUL, backslash and `.` or `..` segments. Names are opaque identifiers, not URLs and not filesystem paths authorized for access.
- Duplicate names: reject exact duplicated UTF-8 spelling. Also reject distinct spellings that Swift String would treat as canonically equal—otherwise a Swift dictionary can silently collapse them.
- Alias ambiguity: both `card` and `card.liquid` are disallowed in the same registry; no hidden preference between competing canonical roots.
- Source budget: when rendering a named root, `LiquidEngine` receives that root and all bundle partials, including its root entry if present. The initializer reserves `sum(all source bytes) + maxRootBytes <= LiquidLimits.sourceBytes`, conservatively modeling that duplicate admission. The downstream engine owns the true runtime gate.
- Parsed once: the bundle creates reusable `LiquidTemplate` instances at admission. No hot reload or automatic invalidation. To update templates, prepare a new immutable bundle and arrange an application-level renderer/service update.
- Dynamic names: Liquid source may contain dynamic partial paths; actual resolution is restricted to the explicit compiled map and the existing Liquid engine's semantics. No fallback to host files.
- Missing names: `LiquidVaporError.templateNotFound` for absent requested roots; native Liquid missing-partial errors continue to throw for unresolved partials during rendering.

## Risks and future work

Swift-Liquid's public `templates: [String: LiquidTemplate]` parameter ultimately uses Swift dictionary lookup, which does not distinguish canonically equivalent string names. The conservative bundle rejection prevents ambiguous user-supplied names from entering this map, but does not make upstream dictionary semantics byte-exact for all possible names in Liquid source. Qualification must check whether a partial reference with a different canonically equivalent spelling can match an admitted name. If strict byte identity is required end-to-end, propose a minimal **separate upstream fix** rather than quietly claiming it.

Template source bytes and output `Data` allocations must be included in the application's memory envelope. Adapter checks are independent of LiquidEngine's runtime buffers; aggregate memory claims need an explicit O1 measurement/design gate.

Future async source-loading and cache protocols should be in a small optional module/target, not part of this O0/O1 implementation. Candidate API: `public protocol LiquidTemplateSource: Sendable { func template(named:) async throws -> String }`, but authorization, sandboxing, source identity, cancellation, caching and request/tenant isolation must be designed first.

`Source(name, utf8: bytes)` performs strict UTF-8 validation and throws `invalidTemplateUTF8` for malformed input. The String initializer accepts already-decoded Swift text; it cannot recover invalid bytes replaced by an earlier lossy caller conversion. Byte decoding occurs before bundle quotas; caller-owned ingestion buffers and their construction are outside those quotas.
