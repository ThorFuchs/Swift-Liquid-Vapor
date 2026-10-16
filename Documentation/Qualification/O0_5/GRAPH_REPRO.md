# Graph reproduction and diagnosis — 2026-10-16

Baseline: `c594cd30527bb725a31662144df5efcf0e4aaea5`.
Frozen Swift-Liquid: `fb81cf4ff01f1bf098ceb5fff65638b1271294e0` (1.3.1).
Frozen Vapor: `88754c79b3bb298e2ff2765b092691aae8c757b1` (5.0.0-beta.4).

## Executed matrix

| Probe | Exit | Seconds | Lock |
|---|---:|---:|---|
| liquid-only | 0 | 6.09 | generated |
| vapor-only | 124 | 480.49 | none |
| combined | 124 | 480.29 | none |
| original-root-dump | 0 | 2.06 | see receipt |
| original-root-normal-resolve | 124 | 480.94 | see receipt |
| collections-release-compatible | 0 | 5.13 | see receipt |
| vapor-release-compatible | 0 | 86.23 | see receipt |
| original-root-compatible-resolve | 0 | 130.48 | see receipt |

Exit 124 is the runner's documented bound, not an upstream diagnostic. The three
matrix packages use the supplied generators unchanged, no candidate lock, and
separate writable scratch, repository cache, manifest/configuration/security and
compiler module-cache paths. They ran one at a time with the matched Xcode 27.2
compiler and SDK 27.2. `--manifest-cache local` and explicit environment paths are
in every receipt. No sandbox or SDK check was disabled.

Logs, command JSON, process snapshots and bounded one-second samples are in
`logs/O0_5/graph-matrix/` in the packet (the repository keeps them under Evidence).
The Liquid-only genuine generated lock is preserved. The initial Vapor-only and
combined runs produced no lock. No target compilation was observed in those runs.

## Last observed stage and limits of diagnosis

The Xcode Vapor-only, combined and original-manifest normal resolves evaluated
many real dependency manifests and last reported selecting service-lifecycle
2.13.0. Later samples show an active SwiftPM worker, with the main thread waiting
and no compiler/Git child in the captured subtree. String/set operations appear
on an unsymbolicated stack. `nm`/`atos` did not recover the internal function.
This establishes bounded noncompletion after manifest/version processing; it does
not establish an infinite loop, precise solver function or a SwiftPM defect.
The real one-pin Vapor root reproduces the observation without adapter or Liquid
code. It is the smallest reproduced root here, not a globally minimized transitive
SwiftPM bug certificate.

Own SwiftPM commands are serialized. G0 and graph launches checked for other
SwiftPM jobs. Other host jobs started later, including near the end of the combined
bound and during the original Xcode-root run. Whole-host exclusivity is therefore
not claimed. Process evidence captures these limits, disk/RSS observations and
wrapper termination. No unrelated process was killed. Native build/test guard
scope was later narrowed explicitly to this workspace after prolonged external
job activity; see TOOLCHAIN_SELECTION.md and native-guard-scope-change.json.

## Tested hypotheses and working selection

Three original local named/default-trait controls pass with the corrected Xcode
compiler driver. Five real Collections 1.6.0 / Async Algorithms 1.1.5 controls also
pass: conditional traits, defaults disabled, explicit equivalent traits, and two
`.git` URL-spelling variants. These do not reproduce the Vapor noncompletion.
The separately prepared `trait-edges` family was not executed. Exact fixtures and
genuine control locks are saved under source/Development/O0_5-Repro.

[SwiftPM issue 10478](https://github.com/swiftlang/swift-package-manager/issues/10478)
and [PR 10479](https://github.com/swiftlang/swift-package-manager/pull/10479)
were research leads about mixed trait state. The public attached repro was
inspected and hashed in temporary storage. No matching internal cause, inclusion
of a particular fix in a local binary, or responsibility of either pinned upstream
has been proven. No issue/comment was submitted.

The installed Swift 6.4 release package manager initially failed before resolution:
its binary PackageDescription module was built with SDK 15.2, which Xcode's
compiler rejected against SDK 27.2. That is a distinct environment diagnostic.
Using the official `SWIFTPM_CUSTOM_LIBS_DIR` option selects the unmodified Xcode
ManifestAPI/PluginAPI with the same Xcode compiler and SDK. A fresh small control
then passed, the same frozen Vapor-only root resolved normally, and the actual
adapter's normal resolution succeeded with the candidate lock removed. Binary and
library hashes, official-source references, full invocation environment and failed
attempts are preserved. No installed toolchain file was changed.

This demonstrates a working package-manager selection on this host, with an
observed difference from Xcode's bundled package manager. Cache warmth, host load
and the internal Xcode SwiftPM mechanism are not fully isolated. The outcome must
not be generalized to a certified internal bug diagnosis or to every Swift 6.4
installation. Full native build/test results are reported separately.

## Lock and infrastructure integrity

The original candidate's 31 version/revision states equal those in the successful
normal root lock. The generated lock adds a real originHash and changes three URL
spellings; it is not the manually assembled candidate relabeled. See
LOCK_QUALIFICATION.md and root-generated-lock-comparison.json. All 31 materialized
checkout heads were independently verified, with clean tracked upstream source.

The first three synthetic controls failed because the runner followed the swiftc
symlink to swift-frontend. They are preserved as instrumentation failures, followed
by successful corrected-driver runs. They did not affect the initial three-way
matrix, whose SWIFT_EXEC was unset. Two later new HTTP fixture type-check failures
are retained in the native logs, followed by corrected runs. No failed receipt was
overwritten or counted as a pass.

Completed diagnostic storage and completed Debug output were reclaimed for measured
disk pressure only after saving manifests, generated locks, samples, logs and
compiler artifact hashes. Cleanup receipts enumerate paths and disk before/after.
No shared cache was purged. Later APFS-cloned repository caches have independent
writable paths; their source and seeding commands are recorded. Exact command arrays,
exit codes, start/end times and bounds are in TOOLCHAIN_AND_COMMANDS.json and each
per-command receipt. No timeout is evidence of successful qualification.
