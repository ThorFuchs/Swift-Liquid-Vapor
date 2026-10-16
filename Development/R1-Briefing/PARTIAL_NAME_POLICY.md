# R1 — Partial identity, normalization, and exact source spellings

**Observed source:** `Sources/LiquidVapor/LiquidVaporTemplates.swift` compiles templates into `[String: LiquidTemplate]` and uses `compiled[name]` followed by `compiled[name + ".liquid"]`. Swift dictionary key equality follows Swift `String` canonical equivalence. `LiquidObject`'s scalar-exact key comparison does **not** alter this template-name lookup.

## Distinguish three separate claims

1. **Declaration duplicate/alias prevention**: `LiquidVaporTemplates` rejects two supplied names that compare canonically equivalent, and selected suffix alias collisions. Tests pass this.
2. **Exact identity of runtime template *lookup***: not guaranteed for source-level include or dynamic path requests. A composed/decomposed spelling can select the same map entry. Tests already observe this.
3. **Security/release policy**: only a caller-provided, trusted set of static template names/values may be relied on where selection has authorization consequences; name validation itself is not a sandbox or authorization mechanism.

An ASCII-only source-name declaration profile is insufficient to prove exact lookup of arbitrary user-supplied names: some non-ASCII characters are canonically equivalent to ASCII characters (notably Kelvin sign U+212A and `K`). Likewise a dynamic include can construct an alternate Unicode spelling at runtime. Tests need both *declaration* and *lookup* adversaries.

## Required adversarial tests

- Distinct keys `é` and `é`: reject ambiguous declarations, and demonstrate the existing loose lookup resolution without claiming safety.
- `K` and Kelvin sign `K`: one declared ASCII name and an alternate Unicode lookup; ensure any proposed ASCII-policy claim includes runtime lookup verification.
- `{% include selected %}` with arbitrary caller-provided `selected`; compare exact-vs-alias. Literal include, isolated render and `.liquid` suffix precedence deserve separate tests.
- Duplicate exact names, different case, backslash, path traversal, NUL, leading slash, percent escapes and Unicode normalization; do not invent URI decoding for a purely named in-memory map.
- Bounded total templates, source bytes and key bytes. Invalid requested names never touch disk/network (current product has no such capability).

## Two release-policy candidates

**A — Short-term prerelease (recommended if no upstream change):** explicit known limitation, no promise of scalar-exact partial-name selection, no normalization, and prominent warning not to authorize template selection using arbitrary user-controlled names. Where needed, applications validate candidate names against their own fixed, trusted allowlist before calling the engine. This can be a defensible beta *after maintainer sign-off*, but not an exact-identity claim.

**B — Strict stable contract (separate upstream API proposal):** add a scalar-sequence-keyed `LiquidPartialRegistry` or equivalent ordered map to Swift-Liquid. Ensure both root and nested include/render resolution use this registry. Preserve old dictionary overload and explain its existing behavior. Define duplicate rejection, Unicode identity, suffix fallback, finite work/retention, error precedence and cancellation. Requires a separate Swift-Liquid PR and full conformance/ABI review. Do **not** implement this upstream change from the adapter session.

## What Codex may do in R1

Record a release decision matrix; test the actual current alias behavior; document A precisely; make an additive opt-in validation helper in the adapter only if it *provably* checks **every** externally exposed lookup boundary. If not provable, do not ship a cosmetic strictness flag. Write and retain the B RFC, no upstream mutation.

**Maintainer sign-off required** before publicly choosing A or B or publishing a first prerelease. No hidden rewrite or canonical-equivalence folding is acceptable.
