# Public source and NOTICE review proposal — 2026-10-16

The shipping Package.swift and all four Sources/LiquidVapor files remain identical
to accepted commit c1fea231. One library product, two direct dependency revisions,
the public signatures and deployment declaration remain unchanged. The return
includes source hashes and a public declaration snapshot. This is source/API
evidence, not a promise of binary ABI stability across Swift or Vapor beta releases.
The build's generated ABI JSON is a NO_MODULE placeholder and is nonqualifying.
The actual native public symbolgraph was extracted successfully (53 symbols)
after selecting a private compiler cache and supplying the completed native
build's generated Clang module maps. Earlier cache/module-map setup failures and
a 60-second bound remain recorded. No compiler-bug or binary-stability claim is
made. The real Vapor witness symbols and compiler-produced public symbolgraph
provide independent evidence alongside the unchanged shipping source.

The fresh generated 31-pin lock is byte-identical to the accepted genuine lock.
The actual checkout audit verifies all 31 HEADs, clean tracked sources and root
license/notice files with SHA-256 and identifying text. The direct dependencies
are Swift-Liquid 1.3.1 (Apache-2.0) and Vapor 5 beta.4 (MIT). No implementation
from Swift-Liquid, Vapor or SwiftPM is vendored into adapter source. Their
separately fetched build checkouts are excluded from the source return.

LICENSE and NOTICE remain unchanged. Proposed maintainer actions before initial
publication are to confirm the copyright holder and contributor attribution,
approve the proposed Apache-2.0 terms for original adapter work, and review which
third-party notices accompany the intended source or binary distribution. Preserve
Vapor's MIT copyright/license text and applicable Apache notices. Inventory and
file hashes provide provenance; they do not settle legal compatibility or all
transitive distribution obligations. No copyright ownership is invented here.

The previous 11 development-only trailing-whitespace lines were mechanically
cleaned. Received briefing bytes remain in the original ZIPs and Git baseline;
extracted briefing checksum files were refreshed with before/after hashes in
whitespace-cleanup.json. The R1 original briefing ZIP is included intact.
The product/test files from O0.5 were not reformatted or rewritten.

No generated modules, .build outputs, machine-local dependency checkouts, private
credentials, alternate engines or internal signature shims are product sources.
The independent R1 consumer uses a relocatable local adapter dependency and copies
the public example byte-for-byte. VaporTesting belongs only to its test target.

No version, license decision, merge, GitHub push, remote PR, tag, registry update
or release is authorized or performed by this work.
