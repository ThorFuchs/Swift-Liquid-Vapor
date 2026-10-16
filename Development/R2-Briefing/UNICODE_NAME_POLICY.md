# R2 Unicode Template-Name Policy — Explicit A/B Decision

## The precise issue

`LiquidVaporTemplates` stores compiled templates in `[String: LiquidTemplate]`, checks declarations for canonical-equivalent collisions, and looks up requested names using Swift dictionary/string equality plus optional `.liquid` suffix fallback. This fails scalar-exact runtime identity: if the only declaration is composed `é`, a request for decomposed `e` plus combining accent can select it; likewise ASCII `K` and U+212A Kelvin sign. R1 measured root lookups, literal/dynamic `include`, isolated `render` and both suffix forms. This is **not** corrected by ensuring declarations do not collide.

`LiquidObject` scalar-exact model property keys are distinct from template-name resolution. A caller/host selection check performed with Swift `==` is insufficient because canonical normalization behavior may recognize alias spelling. The exact UTF-8 byte sequence or full scalar values must be compared by an intentionally exact mechanism.

## Candidate A — restricted prerelease

Allow the existing implementation only for **trusted roots and trusted template names**. Host must prevent untrusted input from controlling root paths or dynamic includes/renders, or apply an exact allowlist *before* every such selection; simple caller-side admission does not prove interception of all nested dynamic lookup paths. Explicitly document canonical aliases, absence of scalar-exact authorization, no built-in filesystem/network loading, shape validation and limits. No misleading `strictUnicodeNames` switch that does not change the underlying loader.

This is **a viable beta/pilot policy** if it is publicly described and signed off, not a gold-standard exact-identity guarantee. It should not quietly become stable policy for a general app handling untrusted template selectors.

## Candidate B — scalar-exact engine registry

Prepare an upstream Swift-Liquid RFC for a typed ordered partial registry that compares scalar values exactly for root, literal `include`, dynamic `include` and isolated `render`. Preserve historical `[String: LiquidTemplate]` overload compatibility by keeping existing behavior or issuing a separate migration strategy. Specify byte-exact/suffix precedence, duplicate aliases, canonical collision detection as distinct rules, case comparison, never joining arbitrary `..` or absolutes, capacity/cancellation and source-retention limits.

Candidate B is preferable for a stable, general-purpose, exact-identity contract, but **requires explicit approval for upstream Swift-Liquid modifications**, a separate implementation lane and requalification of the parent engine and Vapor adapter. Do not modify upstream under R2 by default.

## Control-tower recommendation

**Recommend B for eventual stable release**, given the project's strict key/semantic objectives. **Recommend A only if the maintainer wants an earlier beta restricted to trusted template selection.** Since the owner has not yet authorized either public policy, R2 must record `DECISION_PENDING` until approval, not silently choose or tag.

The Codex task is to produce a decision-ready RFC and user-readable contract with exact counterexample transcripts. It may improve adapter docs/tests and a safe host example, but must not claim to fix nested lookup without changing its underlying identity machinery.
