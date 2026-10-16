# R2 ThreadSanitizer, Toolchain and Platform Policy

## R1 evidence

- **ASan PASS:** full 62/62 root tests, instrumentation verified at adapter/Liquid/Vapor/test executable boundaries.
- **TSan BLOCKED:** compile failed before tests. Pinned `swift-collections` 1.6.0 revision `a0cb0954ecb21e4e31b0070e6ed5674e8556685a` under thread instrumentation reports `lifetime-dependent variable 'self' escapes its scope` for compiler-generated deinit in `RigidDeque+Consumption.swift` near lines 207/215.
- Minimal one-pin control: normal source resolve and Debug compile passed; adding TSan failed with the same diagnostic in approximately 6.21s. This isolates the compiler/package/trait interaction. It does **not** prove a root cause, sanitizer runtime behavior, or race-freedom.
- Genuine target `arm64-apple-macos26.2`, selected SDK macOS 27.2, execution host macOS 27.0. No runtime on macOS 26.2. Apple's load-command SDK metadata discrepancy is recorded; do not infer an invalid SDK or bypass from it alone.

## R2 actions

1. Preserve exact repro and provenance. Prepare a separately reviewable upstream issue/report document: pinned toolchain, Collections version/trait, minimal code/manifest, passing ordinary Debug, failing TSan, exact compiler command and diagnostic, sans personal file paths or unrelated data. **Do not file a report without approval.**
2. If a supported new toolchain/dependency version is available and there is explicit authorization, evaluate it in a new isolated graph (do not replace frozen 31-pin lock as a shortcut). Qualification requires Debug, Release, full ASan, full TSan and independent consumer at the new exact snapshot. Without such authorization, leave TSan as BLOCKED.
3. When macOS 26.2 host/VM is available, run a real native render and HTTP test there; retain environment/target/module compatibility hashes and failures. If unavailable, mark runtime NOT_EXECUTED and require maintainer to decide whether the current deployment target is a compile-only promise or to change supported minimum after downstream review.
4. Never compare a historical 39-test *Liquid-only* TSan pass with the full 62-test Vapor package. They are different claims.

## Prerelease/GA policy

A clearly labeled beta may carry a documented transitive compiler-TSan limitation with other concurrency evidence and a maintainer sign-off, but it cannot advertise full TSan qualification. For a highly conservative GA target, prefer demonstrated full TSan and tested declared minimum. The explicit exception/deferral must name the exact toolchain and pinned graph and should expire when relevant dependencies change.
