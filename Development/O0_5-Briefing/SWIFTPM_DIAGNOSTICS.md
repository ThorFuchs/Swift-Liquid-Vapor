# SwiftPM 6.4 / Vapor 5 graph fault-isolation guide

This document is **diagnostic guidance**, not an assertion that SwiftPM, Vapor or a dependency is faulty. The original return showed one real environment mismatch, then separately a not-yet-explained SwiftPM graph-processing stall.

## 1. What the return demonstrates

- Initial `swift package resolve` invoked `/Library/Developer/CommandLineTools/usr/bin/swiftc` with an SDK built for a different compiler build and a protected module-cache location. That attempt failed at the manifest level and should be treated as an **environment configuration error**.
- Later attempts used `DEVELOPER_DIR=/Applications/Xcode-beta.app/Contents/Developer` and unset `SDKROOT`; they fetched/materialized numerous packages and stalled before any evidenced full-package compiler pass.
- `swift package resolve` with force-resolved candidate pins and the alternate native backend also failed to finish within their bounded attempts. The manually assembled `Package.resolved` cannot be assumed valid.
- The main run sometimes overlapped multiple SwiftPM invocations. This could affect locking or resource pressure, but no causation has been established.

## 2. Environment and toolchain proof

On the development Mac, record and compare the following under a single shell and documented `DEVELOPER_DIR`:

```sh
export DEVELOPER_DIR=/Applications/Xcode-beta.app/Contents/Developer
unset SDKROOT
xcodebuild -version
xcrun --find swift
xcrun --find swiftc
swift --version
xcrun --show-sdk-path
xcrun --show-sdk-version
sw_vers
```

If compiler and SDK don't match, **fix toolchain selection first**, not the source. Don't disable the SwiftPM sandbox just to hide a module-cache permission failure. Use caller-owned, writable, explicitly documented scratch and cache paths, and record the filesystem permissions without printing secrets. Avoid concurrent SPM operations and disk saturation.

## 3. Three-way isolation

Use the included `Scripts/graph_matrix.py` to generate three **disposable** SwiftPM packages, each with a single library target:

| Diagnostic root | Pins | Why |
|---|---|---|
| `liquid-only` | Swift-Liquid 1.3.1 exact source revision | Establish swiftpm/host ability to handle small exact dependency |
| `vapor-only` | Vapor 5.0.0-beta.4 exact source revision | Isolate Vapor's transitive graph, traits, macros and SDK requirements |
| `combined` | Both exact pins | Detect actual interaction/identity/solver constraints |

A controlled successful `vapor-only` package does **not** prove the complete `Swift-Liquid-Vapor` target builds; it narrows the problem. A successful combined mini-package proves the dependency graph is realizable under that environment but still needs the real adapter to build and test.

Start with dry-run generation:

```sh
python3 Scripts/graph_matrix.py --output ./GraphRepro --dry-run
```

Then, on the Mac with the intended SwiftPM/Xcode toolchain and explicit authorization to resolve public packages:

```sh
python3 Scripts/graph_matrix.py --output ./GraphRepro --run --phase resolve --timeout-seconds 480
```

Only after a complete successful resolution matrix, optionally compile those repro targets:

```sh
python3 Scripts/graph_matrix.py --output ./GraphRepro --run --phase build --timeout-seconds 480
```

The script runs **one subprocess at a time**, emits full per-case logs and a JSON summary, and never writes to the production adapter worktree or upstream checkouts. It does not automatically `sudo`, disable the sandbox, delete caches or bypass dependency verification. Timeouts are **controlled diagnostic bounds**, not correctness verdicts.

## 4. Root-cause classification for any noncompletion

Classify the last objectively proven stage:

1. **Manifest failure** — SwiftPM never compiled Package.swift. Preserve compiler/SDK paths and errors.
2. **Fetch/cache failure** — dependency downloads or local repository permissions failed. Report concrete exit/network path; no lock rewrite.
3. **Solver/graph processing** — all necessary manifest/checkouts exist but no target build began. Capture exact resolver command, CPU/sample, active processes, progress and cache state. An un-symbolicated sample alone does not prove which solver function stalled.
4. **Package-identity/constraint conflict** — reproducible version mismatch with explicit constraint edges. Preserve minimized manifests.
5. **Compiler failure** — a specific module/target compiler invocation or diagnostic appears. Fix the smallest compatibility defect; don't redefine Vapor 5 APIs by guessing.
6. **Resource constraint** — process was killed, timed out, memory exhausted or disk filled. Report measured system condition separately from a graph solver defect.

Repeatability across clean scratch roots, same source pins and another qualified toolchain should be tested before escalating an alleged SwiftPM bug. Avoid an unbounded wait and distinguish a short timeout from an actual nonprogress reproducer.

## 5. Candidate `Package.resolved` rule

Official SwiftPM documentation treats the resolved file as a leaf package's cache of choices. It is useful for deterministic reproduction but is not independent evidence that the graph is valid. A file manually assembled from observed checkout versions must remain marked **candidate** until a successful resolver and build accept it. The `--force-resolved-versions`/`--disable-automatic-resolution` options are meaningful only in this qualified context.

Official references:
- https://docs.swift.org/swiftpm/documentation/packagemanagerdocs/resolvingpackageversions/
- https://docs.swift.org/latest/documentation/packagemanagerdocs/packageresolve/
- https://docs.swift.org/latest/documentation/packagemanagerdocs/packagedescribe/
- https://github.com/vapor/vapor/blob/88754c79b3bb298e2ff2765b092691aae8c757b1/Package.swift

## 6. Stabilization policy

- No direct pin upgrades without review.
- No blanket shared-cache purge; produce isolated diagnostics instead.
- Do not mutate third-party package manifests to create a false green result.
- A Vapor trait reduction is a **research-only** isolation variable until `Vapor` and `VaporTesting` protocol, features, route behavior and integration tests are qualified with that exact manifest.
- Keep a minimum repro even after unblocking the full graph; it is valuable regression evidence for Xcode/SwiftPM beta evolution.
