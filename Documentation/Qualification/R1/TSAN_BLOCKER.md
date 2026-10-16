# Full TSan compile blocker and one-pin reproducer — 2026-10-16

The full package ThreadSanitizer command exited 1 during dependency compilation,
before any of the 62 tests ran. It did not report a runtime data race. The diagnostic
is `lifetime-dependent variable 'self' escapes its scope` in compiler-generated
deinit at Swift Collections RigidDeque+Consumption.swift:207, with the reported
escape at line 215. The full failed frontend command includes -sanitize=thread,
the real Xcode Swift 6.4 compiler/27.2 SDK and the upstream lifetime features.

A separate original fixture under Development/R1-Repro/collections-tsan depends
only on swift-collections at the same frozen transitive revision
`a0cb0954ecb21e4e31b0070e6ed5674e8556685a` (1.6.0), with the already-active
UnstableContainersPreview trait. It imports DequeModule and has no Liquid, Vapor,
adapter implementation or copied external source.

| Independent control | Exit | Seconds | Result |
|---|---:|---:|---|
| Normal resolution, no candidate lock | 0 | 9.32 | Genuine one-pin lock, same frozen Collections SHA |
| Ordinary native Debug build | 0 | 12.29 | Dependency and original marker compile |
| Native Debug with TSan | 1 | 6.21 | Same deinit lifetime diagnostic |

Scripts/run_r1_collections_repro.py records all exact commands, tool attestation,
independent writable cache paths, process/disk evidence and raw outputs. Repository
cache is a declared APFS clone; this is an independent compiler failure control,
not a second cold graph claim. The normal Debug control prevents treating every
build or trait use as unsupported. Full-package ASan and normal Debug/Release
already pass on unchanged shipping source.

This isolates the observed failure to this compiler/Collections/lifetime-feature
combination under TSan, without proving which implementation is defective. It is
not a SwiftPM graph timeout, a renderer regression or a certified compiler bug.
No dependency source edit, trait disabling, annotation suppression, pin change,
concurrency reduction or sanitizer exception was used to obtain a green claim.

Proposed next move: separately approve a compiler/Collections report using this
minimal manifest, exact versions and diagnostic; or review a supported toolchain
update in its own gate and rerun full native/SAn qualification. No report, upstream
PR, toolchain installation or dependency upgrade is performed by this return.
Full-package TSan is **BLOCKED; tests NOT_EXECUTED**. Historical core-only TSan
receipts remain separately labeled and do not satisfy this lane.
