# ADR-004 — Partial-name release policy (R1 proposal)

**Decision status: final release decision deferred.** No runtime name restriction,
normalization or upstream registry change is implemented in this wave.

R2 superseding recommendation: **B for future stable release**, A only if the
owner explicitly approves an earlier trusted-name beta. See the decision-ready
R2 policy (`Documentation/Qualification/R2/UNICODE_POLICY_DECISION.md` at the tag `archive/pre-lean-2026-12`). The historical R1
recommendation below is retained as history, not an approved current choice.

The pinned Swift-Liquid dictionary API can resolve canonically equivalent Unicode
partial names to the same entry. LiquidVapor rejects colliding declarations but
does not make dictionary lookup scalar-exact. The original accepted core suite
reproduces both root and include lookup aliasing. This remains an explicit open
upstream limitation; no security exploit or exact-key compatibility is claimed.

R1 recommends candidate A: a prerelease with an explicit canonical-equivalence
limitation, subject to maintainer sign-off. Scalar-exact runtime identity remains
unsupported. ASCII declarations alone are insufficient: Swift considers `K` and
U+212A KELVIN SIGN canonically equivalent. A user-controlled dynamic include can
therefore select an ASCII-declared partial through a non-ASCII spelling.

Applications must not authorize template selection using arbitrary names. A
caller-owned allowlist must compare candidate UTF-8/scalars exactly at every
root and dynamic include boundary; validating declarations alone does not do
this. Trusted templates and fixed, trusted selection values are the recommended
application policy. No adapter strictness flag is added: the pinned dictionary
API does not expose a hook covering every nested runtime lookup.

`R1NamingTests` records actual root, literal include, dynamic include and isolated
render behavior for composed/decomposed accents and K/Kelvin names, with suffix
fallback. The native engine's exact-then-suffix precedence remains unchanged;
adapter declarations reject an exact/suffix pair. This evidence is distinct from
declaration collision prevention and from scalar-exact LiquidObject model keys.

An upstream RFC should propose ordered scalar-exact entries, rejection of true
duplicates, the existing exact-then-`.liquid` fallback, and unchanged source,
cancellation and error semantics. Keep the dictionary overload compatible.
No Swift-Liquid or Vapor repository change is authorized by this ADR.

Maintainer decision pending: accept candidate A's documented beta limitation, or
require candidate B's separately approved upstream scalar-exact registry before
release. This document does not choose a public release contract on the user's
behalf, and no prerelease is published.
