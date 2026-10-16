# Deferred upstream contract proposal — 2026-10-16

No upstream edit or issue submission has been performed. Both upstream commits
remain frozen. This is a review proposal, not an implemented API.

Swift-Liquid's `templates: [String: LiquidTemplate]` boundary uses Swift dictionary
key equivalence. Composed and decomposed Unicode names can therefore select the
same partial despite differing scalar sequences. LiquidVapor rejects colliding
declarations, but that does not make subsequent dictionary lookups scalar-exact.
The accepted native core suite already observes this behavior for root and include
lookup. ADR-004 keeps the final release policy explicitly deferred.

Propose an additive upstream registry taking ordered entries and preserving key
identity by Unicode scalar sequence (UTF-8 comparison is equivalent for valid
Swift strings). It should reject true duplicates and preserve the reviewed
exact-name-then-`.liquid` lookup precedence. Keep the current dictionary overload
source-compatible, documenting its canonical-equivalence behavior. Do not normalize,
rewrite template literals, or silently change existing dictionary semantics.

Qualification would require direct root/include/render tests for composed versus
decomposed names, non-BMP characters, exact duplicates, suffix precedence and unknown
names. Parser, escaping, arithmetic, limits, error precedence and cancellation must
remain unchanged. The registry's retained key storage and lookup work need explicit
bounds; this alone would not establish cumulative adapter/engine metering.

Until separately authorized and qualified, recommend a documented prerelease
limitation and caller-owned allowlists of simple ASCII names when identity matters.
No new public naming restriction is imposed by this wave. Maintainer review must
choose a verified naming profile or the documented limitation before release.

The SwiftPM graph investigation is a separate concern. An unsymbolicated worker
sample and a timed-out resolve do not establish a defect in either pinned upstream.
Any SwiftPM report should contain the actual minimal graph, controls, binary hashes,
compiler/SDK paths and samples, while distinguishing observations from hypotheses.
