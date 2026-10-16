# R1 toolchain and clean-runner contract — 2026-10-16

The fresh local normal resolution used no Package.resolved and empty independent
scratch, repository cache, manifest configuration, security and compiler module
cache paths. It exited 0 in 185.45 seconds and regenerated the accepted lock
byte-for-byte: SHA-256 `96607a33c9927fbc73932604c86343a667dd5c5aabb6783778f93566cc39394e`,
31 pins, originHash `528d76f08a1da88fd57371a9872e441684d36ffff89ce3bbd6f551d22f0e308f`.
All materialized checkout HEADs match, and tracked upstream source is clean.
The initial resolver snapshot is the unchanged accepted source; subsequent native
build/test receipts independently hash the added R1 tests before and after.

`Scripts/ci_r1.py` requires operator-provided `R1_XCODE_DEVELOPER_DIR` and
`R1_SWIFT_TOOLCHAIN`. It derives the compiler and SDK using xcrun, verifies that
both belong to the selected Xcode, retains the swiftc driver basename, checks
Swift 6.4 and the reviewed release SwiftPM binary hash, and selects Xcode's real
ManifestAPI/PluginAPI. Invalid inherited compiler/library overrides fail closed.
The script records versions, binary/library hashes, cache provenance, exact argv,
process trees, other SwiftPM activity, timeout, disk reserve and source/lock hashes.
It serializes this workspace's operations. Other host jobs may start independently;
whole-host exclusivity or build timing performance is not claimed.

Official SwiftPM release source at commit
`18da3eb1e770679f6910890fbd52e95af53f67d2` supports
`SWIFTPM_CUSTOM_LIBS_DIR` in UserToolchain.swift:996 and appends ManifestAPI and
PluginAPI in ToolchainConfiguration.swift:150–152. Immutable primary-source URLs
and full-file hashes are in `official-swiftpm-selection.json`. No installed
binary, SDK, sandbox check, process limit or shared cache was changed.

SDKSettings.json and xcrun both identify the selected SDK as macOS 27.2; the exact
settings hash is retained. Native frontend invocations select that SDK and target
arm64-apple-macos26.2. The ASan test executable's LC_BUILD_VERSION records minimum
26.2 and SDK 26.2. This load-command observation is kept separately from the selected
SDK provenance. A minimal direct swiftc control using that same SDK and target
records minimum 26.2 and SDK 27.0. Both exact commands, settings and binary hashes
are retained; load-command SDK metadata is not substituted for selected-SDK proof.
The internal linker convention/cause remains unproven. No older-runtime success
or SDK-validation bypass is inferred.

The workflow now calls this script for cold normal resolution and disabled
automatic-resolution Debug/Release builds and tests. It requires the same two
runner variables and rejects a changed generated graph. It does not provision a
runner or mutate repository settings. The repository has no configured Git remote
and there is no actual external CI runner receipt. **Remote CI remains BLOCKED**;
fresh local evidence is not relabeled a successful GitHub Actions job.

The original Xcode-bundled SwiftPM 480-second failures, process samples and smaller
passing trait controls remain in the unchanged O0.5 return. No new diagnosis of
the internal solver is claimed. The optional negative spike was not repeated:
the accepted evidence already establishes bounded noncompletion, while R1 focuses
on reproducible supported selection. A timeout is not proof of a SwiftPM defect.

To execute locally, supply the two reviewed absolute toolchain directories, then:

```sh
python3 Scripts/ci_r1.py --package-path /path/to/fresh/source \
  --profile /path/to/empty/profile --logs /path/to/receipts \
  --label cold-resolve --timeout 600 package resolve
```

The fresh source must initially have no lock; preserve the expected genuine lock
separately and pass `--expected-lock` when resolving the repository root itself.
For each configuration run build and test with `--disable-automatic-resolution`,
`--jobs 4`, `-Xswiftc -strict-concurrency=complete` and
`-Xswiftc -warnings-as-errors`. These flags apply to the root targets; SwiftPM's
normal suppression of dependency warnings remains visible in compiler receipts.
