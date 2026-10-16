# Native tool selection — 2026-10-16

Use the exact command receipts as the execution record. These settings are local
to each child process; no installed toolchain or global SwiftPM configuration was
edited.

The Xcode 27.2 beta SwiftPM binary did not finish the Vapor-only graph within 480
seconds. The installed Swift 6.4 release SwiftPM binary resolved the same one-pin
Vapor root with Xcode's native compiler, SDK and SwiftPM manifest/plugin libraries.
This is an observed package-manager-specific difference, not proof of an internal
SwiftPM bug or that any particular upstream PR caused it. Synthetic named/default
trait controls and the smaller real Collections/Async Algorithms controls pass
with Xcode SwiftPM, including mixed `.git` URL spelling. They have not reproduced
the full graph's noncompletion.

The installed release's own binary `PackageDescription` module was built with SDK
15.2 and fails Xcode's SDK 27.2 check. That failed diagnostic is preserved. Instead,
the supported `SWIFTPM_CUSTOM_LIBS_DIR` selects Xcode's real native manifest and
plugin libraries. The compiler and SDK stay matched, compilation and sandbox
checks stay enabled, and no substitute protocol or signature module is involved.
The fresh smaller control resolved successfully before this selection was used on
the Vapor-only graph. Normal resolution of the original adapter then passed with
the candidate removed. All 31 actual checkouts matched the generated lock and
native compiler invocations proceeded. The full Debug build and suite have also
passed; the complete executed lane table is in STATUS.md and its receipts.

Paths used by `Scripts/run_o0_5.py`:

| Role | Selection |
|---|---|
| Package-manager entry point | `/Users/thorfuchs/Library/Developer/Toolchains/swift-6.4.0-RELEASE.xctoolchain/usr/bin/swift` |
| `DEVELOPER_DIR` | `/Applications/Xcode-beta.app/Contents/Developer` |
| `SWIFT_EXEC` | `/Applications/Xcode-beta.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/bin/swiftc` |
| `SDKROOT` | `/Applications/Xcode-beta.app/Contents/Developer/Platforms/MacOSX.platform/Developer/SDKs/MacOSX27.2.sdk` |
| `SWIFTPM_CUSTOM_LIBS_DIR` | `/Applications/Xcode-beta.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/lib/swift/pm` |

Compiler: Apple Swift 6.4, `swiftlang-6.4.0.34.1`, clang `2100.3.34.1`.
Host: macOS 27.0 `26A5416b`, arm64. Xcode: 27.2 `27B5019j`.
Binary/library hashes are in `toolchain-binaries.json`, `installed-toolchains.json`
and `native-manifest-libraries.json` under the O0.5 evidence directory.

Each diagnostic has dedicated scratch, cache, configuration, security and module
cache paths. Later warm repository caches are independent APFS clones; seeding is
recorded separately, and no candidate lock is seeded into a normal resolution.
SwiftPM operations launched by this wave run sequentially. Graph/manifest commands
wait for other host SwiftPM jobs before launch. Other jobs can start later;
captured overlaps limit claims of whole-host exclusivity. Repeated whole-host
waits prevented native compilation from starting even after the user said they
would pause other jobs. For native build/test only, the guard was explicitly
narrowed to this workspace, using observed process working directories. Unrelated
project jobs and their overlap are recorded without collecting their paths. No
unrelated process was signaled. Source and lock hashes before/after each native
command establish stable inputs; no performance or exclusive-host claim is made.

Official implementation references for the library selection:
[UserToolchain](https://github.com/swiftlang/swift-package-manager/blob/release/6.4.0/Sources/PackageModel/UserToolchain.swift),
[ToolchainConfiguration](https://github.com/swiftlang/swift-package-manager/blob/release/6.4.0/Sources/PackageModel/ToolchainConfiguration.swift).
Inspected source SHA-256 values and relevant line numbers are preserved in the
research JSON receipts. Branch names alone are not immutable evidence.
