# R1 reproducibility — SwiftPM, toolchain and CI

## State established by O0.5

- Actual adapter graph resolved with the installed Swift 6.4 **release** package manager selecting Xcode 27.2's actual compiler, macOS SDK and ManifestAPI/PluginAPI through `SWIFTPM_CUSTOM_LIBS_DIR`.
- Xcode 27.2 bundled SwiftPM did not complete genuine one-pin Vapor-only and combined graphs within the controlled 480-second windows. Exact cause unproven. Smaller trait and URL spelling controls passed. No proof of a SwiftPM infinite loop, or of a specific fix/issue.
- Main `.github/workflows/ci.yml` *still* selects `swift package resolve` on a self-hosted `[macOS, ARM64, swift-6.4]` runner. There is no remote-green native receipt. A populated warm developer cache is not a clean installation test.
- Final local Debug/Release tests used frozen `Package.resolved` and disabled automatic re-resolution after one **genuine** normal resolve. Its 31 pins and exact origin hash are recorded.

## Required R1 CI design

1. **Runner provision**: identify macOS build and OS versions, Xcode and Swift 6.4 command names/paths, SDK, free disk and available SwiftPM binary; inspect real runner image, not assumed labels. Keep a minimum disk reserve; sanitizer jobs must have additional measured headroom.
2. **Tool selection script**: job-scoped `DEVELOPER_DIR`, `SDKROOT`, `SWIFT_EXEC` and `SWIFTPM_CUSTOM_LIBS_DIR`, all resolved from a controlled real Xcode instance and reviewed official release toolchain. Hash the package manager/compiler/manifest libraries. No permanent host alteration.
3. **Cold resolution**: independently isolated scratch/cache/config/security/module-cache paths. Remove candidate/manufactured lock; run the original manifest's *normal* resolution and capture `Package.resolved`; compare generated 31 states and `originHash` to expected source snapshot. Reproducibility may need cache seeding for performance, but record when cache is warm and include at least one clean resolver test.
4. **Deterministic builds**: after resolution, run `swift build -c debug`, `swift test -c debug`, `swift build -c release`, `swift test -c release` with `--disable-automatic-resolution` plus strict concurrency/warnings. Retain exact commands/exit codes, lock/source snapshots and tests per suite.
5. **Consumer lane**: separate SwiftPM example consumer importing only `LiquidVapor` and `Vapor`. Confirm real `ViewRenderer` ABI/API and application lifecycle through native tests.
6. **CI workflow update**: call an audited job-scoped script, not generic unqualified `swift`; fail immediately if the sanctioned package manager cannot be selected. Logs should not include secrets or broad developer working-tree paths. Do not silently skip a failed graph.
7. **Negative-control spike** (bounded/optional): under reduced host load and a dedicated cache, collect one unsymbolicated/symbolicated Xcode-SwiftPM sample; contrast release SwiftPM. Only file an upstream bug/PR with authorized minimal source/versions and no private paths.

### Pseudocode for *operator-reviewed* tool selection, not a universally portable command

```bash
export DEVELOPER_DIR=/Applications/Xcode-beta.app/Contents/Developer
export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"
export SWIFT_EXEC="$(xcrun --find swiftc)"
export SWIFTPM_CUSTOM_LIBS_DIR="$DEVELOPER_DIR/Toolchains/XcodeDefault.xctoolchain/usr/lib/swift/pm"
RELEASE_SWIFTPM=/absolute/reviewed/swift-6.4.0-RELEASE/usr/bin/swift
"$RELEASE_SWIFTPM" --version
"$RELEASE_SWIFTPM" package resolve
# Compare genuine Package.resolved with the pinned 31-state baseline.
"$RELEASE_SWIFTPM" build --disable-automatic-resolution -c debug     -Xswiftc -strict-concurrency=complete -Xswiftc -warnings-as-errors
"$RELEASE_SWIFTPM" test --disable-automatic-resolution -c debug
```

Derive actual paths from the runner, not from the previous user's machine. Verify `SWIFTPM_CUSTOM_LIBS_DIR` remains supported at the selected release source revision. Do not set `SWIFT_EXEC` to the `swift-frontend` symlink; O0.5 recorded an early instrumentation error when that happened. No SDK or sandbox flags are permitted to be bypassed.

### Why CI readiness is currently a blocker

The current workflow's selection is **not** the selection O0.5 qualified. A fresh runner could hit the same 480-second noncompletion and fail despite fully working adapter code. A qualifying release pipeline must be executable with a reproducible tool-selection contract, or explicitly mark the CI gate BLOCKED and avoid a public release-quality claim.
