# R1 — Sanitizers, portability and logical retention

## Sanitizer plan

Full Vapor 5 package ASan and TSan were not run in O0.5; the preserved 39-test ASan/TSan receipts cover eight **unchanged Liquid-core adapter files** from O0/O1, not the newly enlarged HTTP integration. Execute Debug full-suite address sanitizer and a supported serialized ThreadSanitizer lane separately, with explicit supported toolchain flags and platform conditions. Confirm all tests/fixtures are actually included; do not lower concurrency to hide race failures.

Record process exit, crashes, reports, skipped functions, timeouts, source snapshot, compiler flags and disk/RSS. Distinguish sanitizer diagnostic non-support from a product code failure. Investigate failures with narrow reproduction and rerun all qualification after corrections. No blanket suppression, disabling `Sendable` checking or process-global mutation to earn a green badge.

## Disk and host process conditions

O0.5 full Release tests left the host with approximately 2.1 GiB free in a test receipt. Sanitizers are likely to require substantial additional scratch and symbol space. The runner MUST calculate an evidence-backed minimum free-space and safety reserve **before** launching; do not repeat uncontrolled exhausting jobs. No invented universal memory/disk number will make any machine safe. Only remove **completed local build caches** after archiving hashes/logs; never purge shared caches, unrelated processes or other projects.

## Runtime/platform claim

The package declares macOS **26.2**, but executed on **macOS 27.0** with Xcode 27.2 SDK, Apple Swift 6.4. A minimum macOS 26.2 runtime witness requires an actual compatible host, VM or test rig. A compile/deployment target is not runtime evidence. If the minimum cannot be tested, keep it declared-but-untested and disclose in prerelease notes; do not manufacture success by testing newer macOS.

Vapor 5 beta is not qualified on other supported Apple platforms or Linux by this return. `Swift-Liquid` has broader Apple support, but its platform matrix does **not** transfer to `LiquidVapor`. No device/WASI/Linux success claim without actual runs.

## Memory/retention analysis

Keep separate the reported adapter encoder budget, Liquid's render quotas, buffered `String → Data`, template bundle source AST, raw input retained string, exact key copies, and temporary Codable box graph. A future cumulative ledger would need a cross-library contract; adapter-local meters cannot pretend to account for arbitrary trusted `Encodable` and filter callbacks. R1 should collect one controlled **peak retained bytes / RSS** measurement on large contexts/templates and compare to documented overlap, but avoid throughput/speedup claims (EngineBench owns those).

Record workload description, admitted input/output bytes, peak memory sampling method/limitations, failure at just-below/exact/above limit, and no conflation of logical quotas with process RSS. This is a diagnostic quality gate, not a guaranteed process memory ceiling.
