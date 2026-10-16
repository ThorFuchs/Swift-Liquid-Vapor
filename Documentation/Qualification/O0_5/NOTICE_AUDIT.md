# Source and license inspection — 2026-10-16

`python3 Scripts/audit_native_sources.py --evidence Evidence/O0_5-2026-10-16/source-audit`
exited 0. It verified the original exact tags/commits and clean tracked source,
checked the actual Liquid/Vapor API source hashes and forbidden adapter imports,
and recorded upstream license/notice hashes. This is source inspection, not a
compiler or HTTP witness. `Scripts/audit_resolved_o0_5.py` independently checked
all 31 actual root build-profile checkouts against the resolver-generated lock;
their tracked sources were clean and license/notice hashes were recorded.

Direct dependencies remain Swift-Liquid 1.3.1 (Apache-2.0) and Vapor
5.0.0-beta.4 (MIT), at the frozen revisions. No upstream implementation was copied
into adapter sources, and neither upstream repository was edited. Resolver marker
fixtures and diagnostic tooling are original. Public SwiftPM source references
are linked and hashed; no SwiftPM implementation is vendored. The public issue's
small repro archive was inspected in temporary storage, not incorporated.

The supplied briefing remains attributed to the supplied archive and its verified
manifest. Original failed and shim-era diagnostic evidence remains historical;
it does not qualify native Vapor execution and no signature shim was run in O0.5.

The repository's LICENSE and NOTICE remain unchanged. NOTICE still says initial
copyright attribution and the proposed Apache-2.0 publication license need the
maintainer's review before initial publication. This wave does not resolve that
maintainer decision or publish a package. Hash inspection is not a completed
legal review of every transitive distribution obligation.
