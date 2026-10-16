# R3 — Sanitizer, Runtime and Attribution Qualification

## Pinned result

Full-root **ASan passed** 62 tests in 12 suites, and the standalone host example passed its separate five tests under ASan. Full-root **TSan did not execute any tests**: pinned Swift Collections 1.6.0 under the Swift 6.4 instrumentation configuration produced a compiler diagnostic around a lifetime-dependent `RigidDeque` deinitializer. The one-pin normal Debug control passed, the TSan control failed similarly; this is reproducible toolchain/dependency evidence, **not an observed data race** and not a TSan success.

The original R2 `TSAN_ISSUE_DRAFT.md` is sanitized and currently unsubmitted. Do not post an issue or upgrade Swift Collections/toolchain without the owner's explicit authorization; either may affect the 31-pin graph and require full requalification.

## macOS version scope

`Package.swift` declares macOS **26.2**, while native test host actually ran **macOS 27.0**, SDK 27.2, Swift 6.4. Deployment-target metadata cannot substitute for running on the minimum declared OS. If a genuine macOS 26.2 environment is unavailable, record `NOT_EXECUTED` and state which runtime is actually tested. Do not silently raise/drop platform support without a source-compatibility and maintainer review.

## Memory/accounting claims

Swift-Liquid's own render limits, the Vapor adapter's model-encoding limits, compiled partial bundle, output `String` and `View.data` are **separately** bounded/staged and can overlap. The user-supplied R2 process RSS study demonstrates that materializations coexist but cannot prove a complete peak allocation limit or a single cumulative work ledger. Arbitrary host `Encodable` and filter code is trusted, not sandboxed. R3 should preserve this honest contract and not invent performance scores or RSS guarantees.

## Legal/publication

The R2 notice inventory covers 31 graph packages/55 relevant notice or license text files. It is a useful provenance ledger, not legal approval. The owner must confirm the adapter's copyright, Apache-2.0 original-source designation and obligations for linked binaries/source redistribution, plus upstream MIT/Apache notices and any exceptions. Neither R3 design work nor a passing native test automatically authorizes a release.

A first beta candidate must describe *exactly*: Vapor 5 beta.4 dependency, Swift-Liquid 1.3.1 exact SHA, tested host/OS, full ASan passed, TSan compiler-blocked, macOS 26.2 untested, constrained template naming, host-owned error middleware and external CI status. A stable release requires a separately accepted compatibility/security contract and owner sign-off.
