# Codable and resource decisions — 2026-10-16

The only renderer input bridge is `LiquidObject`. The adapter uses its checked
custom keyed `Encodable` encoder; no JSONSerialization, AnyCodable, unchecked
reflection, fallback Liquid engine, or conversion through JSON text is introduced.
This wave adds no `LiquidCodable`, decoder, host-object projection or Request model.

Keep the starter's explicit rejection of Date, Data, Decimal and unsupported host
objects. Integer conversion must be representable in Liquid's `Int`; Int128 and
UInt128 do not gain a covert Double fallback. Nonfinite numbers, duplicate exact
keys and wrong-kind top-level values fail admission. Custom host encoding/filter
code is trusted code and can perform work outside adapter accounting.

Errors remain separate categories: typed adapter admission errors, native Liquid
operational errors, unexpected host errors, cancellation and HTTP responses.
No error-to-null substitution, diagnostics-recovery rendering or partial-success
view is added. The native test receipts, rather than these design statements,
determine which categories have executed qualification.

| Boundary | Meaning and limit |
|---|---|
| Compiled source bundle | Finite template count, name bytes and source bytes, including selected-root reservation; actual Liquid parser owns parser limits |
| Input encoder | Local nodes, depth and UTF-8 bounds on adapter-owned model construction, with sticky terminal failure |
| Liquid render | Pinned engine owns its source, output, iterations, nesting, steps and context limits |
| Vapor HTTP | Response/body and transport behavior require actual VaporTesting assertions; not interchangeable with the above limits |

These are separate finite limits, not a verified single cumulative allocation or
work ledger. Core boundary fixtures test admitted/rejected values; they do not
measure invocation-wide allocation, peak RSS or arbitrary callback work. A render
may retain source strings/AST, exact key bytes, mutable model boxes, finished
LiquidObject and runtime values, rendered String and final View Data together.
The String-to-Data copy and overlapping retention remain disclosed.

No new adapter peak-retention measurement has been performed in this wave.
SwiftPM process RSS, disk snapshots and samples describe diagnostic/build resource
use only. They must not be reported as renderer-memory measurements. Original
core ASan and TSan receipts are preserved separately from any full Vapor sanitizer
lane. Linux, remote CI and runtime verification at the declared macOS 26.2 minimum
remain deferred unless a distinct executed receipt says otherwise.

Templates remain caller-provided with no implicit disk/network loading, cache,
reload or request projection. Raw Liquid HTML output and explicit `| escape` keep
their existing contract; applications must escape untrusted values explicitly.
No decoder safety or production-release certification is claimed.
