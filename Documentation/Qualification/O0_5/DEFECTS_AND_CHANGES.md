# Changes, failures and open defects — 2026-10-16

Product change: both renderer entry points now use one internal final publication
function containing the same cancellation checks and UTF-8 Data construction.
This removes duplication and lets a native test cancel after real Liquid output
exists. Public signatures, bridge, engine, escaping, errors and resource semantics
remain unchanged. The eight accepted core source/test files are unchanged.

The public example now constructs an Application through `.provided(...)`, imports
only LiquidVapor and Vapor, and leaves lifecycle ownership to the caller. It
compiled in a separate consumer. HTTP fixtures gained byte comparisons, live
sockets, a bounded 17-operation barrier, verified request secrets, real auth/session
state, one independent host failure and 13 failure routes. Two native cancellation
boundary tests were added. The shipping manifest and direct commits are unchanged;
Package.resolved is replaced by the successful resolver's genuine output.

Preserved failures: Xcode Vapor-only/combined/original-root resolves hit 480-second
bounds; first synthetic controls used swift-frontend accidentally instead of the
swiftc driver; initial release SwiftPM comparison failed its real SDK module check;
one host guard expired and another waiting guard was deliberately replaced before
spawning SwiftPM; the expanded fixture first used String instead of PathComponent
and then a concatenated String instead of URI. Corrected native runs passed.
These are not hidden passes or upstream source edits.

Open: internal cause of Xcode bundled SwiftPM noncompletion remains unproven;
this wave establishes a working explicit tool selection. Canonical-equivalent
partial-name lookup remains an upstream dictionary limitation; ADR-004 defers the
release decision and UPSTREAM_RFC.md proposes a separately authorized registry.
No Liquid/Vapor API change was required for the actual native integration.
No source bug workaround, signature shim, moving upstream pin or suppressed SDK
validation was used. Original failed/sanitizer/shim-era evidence is historical,
kept separately from the successful native O0.5 receipts.
