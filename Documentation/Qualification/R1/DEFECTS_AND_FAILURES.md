# R1 failures and narrowed claims — 2026-10-16

Two new-harness compile failures were retained before the successful full native
Debug run: the logging capture needed an explicit Logging import, then the pinned
swift-log required LogHandler.log(event:) rather than a deprecated default witness
under warnings-as-errors. The corrected harness captures the real LogEvent,
including its error and metadata. Shipping adapter code was unchanged.

Actual default HTTP disclosure is a host/framework policy finding. Debug can expose
host descriptions even with Environment.production; Release still preserves host
Abort reasons and headers; captured default debug logging includes sensitive
fixture values. The fixed-response/no-raw-log proposal is confined to tests and
requires maintainer review before deployment. No default Vapor behavior is silently
changed or claimed to redact arbitrary host code.

Canonical runtime template aliasing is reproduced for accent spellings and
K/Kelvin, including dynamic includes. Declaration validation does not fix it.
Exact-runtime identity remains unsupported; the final public release policy stays
deferred. No cosmetic source-name filter, normalization or upstream edit is added.

Optional symbolgraph extraction initially did not produce a qualifying API dump: the first
invocation omitted a private compiler-cache path, hit sandbox-denied cache writes
and terminated with signal 11; the corrected isolated invocation reached its
60-second bound. A warm retry then reported missing CNIOAtomics. Passing the actual
generated Clang module maps from the completed native build fixed that setup:
the final extractor exited 0 with 53 public symbols. The build's ABI JSON remains
a nonqualifying NO_MODULE placeholder. Earlier failures do not establish a
compiler defect. Public source hashes are unchanged, and real native Vapor
conformance symbols were independently captured.

The original Xcode SwiftPM graph timeouts remain unexplained. R1 does not repeat
the optional spike or relabel historic controls. Cold normal release-SwiftPM
resolution passes with matching compiler/SDK/manifest libraries; actual external
CI and the macOS 26.2 runtime remain unavailable and unqualified. Sanitizer outcomes
and any resource stops are recorded separately in SANITIZER_AND_PLATFORM.md.

Full-package ASan passes 62/62 with actual instrumentation audited in the adapter,
Liquid engine, Vapor Application and complete test executable. Full TSan exits 1
before tests because Swift Collections RigidDeque deinit fails lifetime checking.
An independent one-pin normal-resolve/Debug control passes, and adding thread
instrumentation reproduces the diagnostic in 6.21 seconds. TSAN_BLOCKER.md retains
the minimal fixture and proposed separately approved report. No workaround was
applied, and no full TSan runtime/race-free claim is made.

The first return assembly failed with errno 28 (no space left on device) while
copying evidence. No valid ZIP was produced. The failure receipt is retained;
completed consumer build outputs were hashed and reclaimed, and the incomplete
packet directory removed. Packaging now calculates headroom from actual source,
log, Git-object and prior-ZIP bytes before creating the candidate directory.
This recovery does not change shipping source, test inputs or native results.

Final coverage review distinguished self-cancellation before a sleep attempt from
cancellation of an already suspended filter. A supplementary consumer test now
parks a checked continuation, observes that state through actor re-entry, cancels
the render, then resumes it and requires CancellationError plus a JSON 500 with no
partial/model bytes. Its first compile attempt was stopped by the one-GiB disk
guard before tests ran. That resource-stop receipt is retained; only completed
task-owned caches and a redundant expanded superseded packet were reclaimed.
The unchanged verified superseded ZIP remains preserved. The final supplement is
reported separately from the original 62-test root qualification matrix.

No new renderer behavior, direct dependency, upstream patch, loader, cache,
LiquidCodable product or request projection was introduced. No merge, push, remote
PR, tag, license decision or release was performed.
