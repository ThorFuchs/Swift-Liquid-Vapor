# Unicode name release decision — PENDING owner approval

Recommend **B for a future stable release**: separately authorize an upstream
scalar-exact registry programme and requalify engine plus adapter. **A is only a
restricted beta proposal**, available if the owner explicitly approves trusted
template selection and the exceptions below. R2 implements neither an upstream
change nor an adapter strictness switch. Public release remains HOLD.

| Declaration UTF-8 | Runtime candidate UTF-8 | Current result |
|---|---|---|
| `é` = `c3 a9` | `e` + U+0301 = `65 cc 81` | Canonical alias selects declaration |
| ASCII `K` = `4b` | Kelvin U+212A = `e2 84 aa` | Canonical alias selects declaration |

R1 native Debug, Release and ASan logs demonstrate each pair for direct root,
literal include, dynamic include and isolated render, with both direct and
`.liquid` declarations: 16 rows per lane, 48 total. R2 preserves those tests and
their exact source/lock identity. Declaration collision rejection does not
repair lookup identity. ASCII-only declarations still admit the Kelvin alias.
Scalar-exact model object keys are a separate API and do not fix template names.

Root guidance, demonstrated in the independent host example:

```swift
allowed.first { $0.utf8.elementsEqual(candidate.utf8) }
```

Return the approved stored spelling, bound untrusted candidate bytes *before*
calling this helper, and reject candidates absent from that finite allowlist.
Do not use `Set<String>`, `[String: …]`, Swift `==`, normalization or suffix
stripping as authorization. Compare all bytes (or complete scalar sequences).
The helper rejects both aliases, case changes, traversal and an unlisted suffix.
It only guards the explicit root call. It cannot intercept nested Liquid
include/render. Trusted templates must use trusted literal names, and every
dynamic selector (including values produced by filters/assignments/objects)
must be trusted or exactly constrained at its source. Untrusted templates or
indirect selectors are outside candidate A. No automatic disk/network lookup
exists; a future loader would require a separate sandbox/identity design.

Current engine suffix lookup tries the exact candidate first, then candidate
plus `.liquid`. Native engine evidence with both keys selects the exact one;
adapter declarations reject `part` plus `part.liquid` ambiguity. Case is not
folded; `%2e%2e` is a literal spelling, not URL-decoded. Declaration name-byte
limits do not meter arbitrary runtime lookup names. None of this creates
scalar-exact runtime authorization.

Candidate B RFC: add a typed ordered engine registry using exact bytes/scalars
for root, literal/dynamic include and isolated render; specify exact-before-suffix
precedence, explicit collision/alias diagnostics, case-sensitive identity, bounded
name/source/count retention, cancellation and malformed UTF-8 ingestion. Keep the
old dictionary overload compatible or explicitly version its migration. Provide
cross-engine/adapter tests for all paths, canonical pairs, suffixes, diagnostics,
quotas and concurrency. Approval is required before touching Swift-Liquid; no
upstream checkout or pinned source was edited in R2.

Owner decision fields: chosen A/B = **PENDING**; restricted beta accepted =
**NO APPROVAL**; upstream implementation authorized = **NO**; release approval =
**NO**. This document is decision-ready evidence, not a signed policy.
