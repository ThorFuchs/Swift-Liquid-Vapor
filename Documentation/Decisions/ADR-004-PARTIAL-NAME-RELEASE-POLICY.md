# ADR-004 — Partial-name release policy (O0.5)

**Decision status: final release decision deferred.** No runtime name restriction,
normalization or upstream registry change is implemented in this wave.

The pinned Swift-Liquid dictionary API can resolve canonically equivalent Unicode
partial names to the same entry. LiquidVapor rejects colliding declarations but
does not make dictionary lookup scalar-exact. The original accepted core suite
reproduces both root and include lookup aliasing. This remains an explicit open
upstream limitation; no security exploit or exact-key compatibility is claimed.

For a future prerelease review, recommend retaining this documented limitation
and telling applications to supply an explicit allowlist of simple ASCII names
when exact name identity matters. The native Vapor fixtures use that profile;
it is a fixture/profile choice, not a new public admission rule. A stable release
policy needs maintainer review of either a verified restricted profile or a
separately qualified upstream scalar-exact registry.

An upstream RFC should propose ordered scalar-exact entries, rejection of true
duplicates, the existing exact-then-`.liquid` fallback, and unchanged source,
cancellation and error semantics. Keep the dictionary overload compatible.
No Swift-Liquid or Vapor repository change is authorized by this ADR.
