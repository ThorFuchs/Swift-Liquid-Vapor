# Local rich adapter integration — 30 October 2026

Status: **IN PROGRESS / PUBLIC RELEASE HOLD**. This branch selects the owner's
local Swift-Liquid candidate `902ecadadf9bca20adc5b496ddec47f058e016a3`
(tree `52f2e8555464996ab616be71038661837375a1c2`), independently of the later
conformance branch. Vapor remains at `88754c79b3bb298e2ff2765b092691aae8c757b1`.
The generated 31-pin lock has SHA-256
`e44a55ca8e2f18bb81b4a3ab3626abbe0f948a44e98d9f14471cf53a26c8139c`;
comparison with the preserved baseline shows only the Liquid revision changed.

The release API audit subsequently identified a source-compatibility break:
adding `incompatibleTemplateProfile` to the existing `LiquidVaporError` made a
previously exhaustive external switch fail to compile. The original enum was
restored and the new profile error moved to additive `LiquidVaporExactError`.
A separate-module Swift compiler control passed on the old and fixed enum and
failed on the pre-fix candidate. Original pre-fix logs remain preserved. Fresh
post-fix runs on the same 31-pin graph passed 69/69 in each of Debug, Release
and full Debug ASan, with source and lock hashes unchanged before and after.
The separate public consumer, including its exhaustive legacy-error switch,
resolved the matching 31 pins, built and ran successfully. It used copied local
caches and a local Liquid mirror, not a cold public resolve. The independent
33-pin combined-graph receipts below still predate the source change and must
not be relabeled as post-fix results.

The consumer fixture originally relied on the name of its parent checkout;
an isolated checkout named `Package` reproduced an unknown-package error. The
fixture now declares the local dependency name explicitly, and the same renamed
checkout resolved, built and ran successfully with the original 31 pins forced.
An initial normal resolution of the revised fixture selected newer
`swift-configuration` and `swift-crypto` versions in the disposable consumer;
that drift was detected and retained, then the original lock was restored and
validated with `--force-resolved-versions`. The owner lock never changed.

The candidate exists in a local checkout and is not represented as available
from GitHub. Local resolution used an ignored package-local mirror to a task-owned
bare repository, and a task-scoped Git configuration for the exact cached
`swift-http-server` submodule revision. The first attempt failed due to restricted
network access; the next failed on a Keychain request. A retry using the Swift
6.4.0 release package manager, Xcode's matching compiler/SDK/SwiftPM libraries,
`--disable-keychain` and the local submodule mapping exited 0. No global Git
settings or upstream source were modified. An independently reachable revision
and clean external build remain required for distribution.
For local recovery, the ignored return directory contains a complete Git bundle
of the selected Liquid history; a separate bare clone reproduced tree
`52f2e8555464996ab616be71038661837375a1c2`. The bundle is not publication or
proof that GitHub can resolve the candidate.

The currently installed Xcode is 27.2 build 27B48 with Apple Swift 6.4.2 and
macOS SDK 27.2. This is not the previously qualified R1 Xcode build 27B5019j;
these local receipts do not transfer that exact-toolchain qualification. The
SwiftPM native build engine was initially used because the default swiftbuild
engine twice failed to create Clang temporary files inside the desktop sandbox.
SwiftPM's native engine is deprecated. The later successful default-engine
Release comparison ran outside that sandbox, with local TCP access.

## Current tests

- The new exact and rich suite passed 4/4 Debug tests, including real loopback
  TCP, 16 simultaneously overlapping requests, separate request headers,
  exact root/partial Unicode spelling, typed unavailable errors, cancellation,
  source/output caps and once-encoded output. The first TCP attempt failed
  because sandbox socket binding was denied; local loopback access was then
  granted for the successful run.
- The initial full Debug suite ran 66 tests with 2 failures: both historical
  tests expected host context to be hidden inside `{% render %}`. The owner
  subsequently approved the candidate's behavior: original host inputs remain
  visible, caller-local assignments are hidden, and explicit bindings work.
  The historical failed runs remain in the local evidence. The updated full
  Debug suite passed 67/67 tests, including witnesses for ordinary and rich
  render scope, TCP and request isolation. After adding two cancellation
  diagnostic tests, the source-matched full Debug rerun passed 69/69.
- The Release build succeeded and the focused rich suite passed 5/5. Two full
  Release attempts terminated with signal 6, `freed pointer was not the last
  allocation`. The failure also reproduced in the pre-existing HTTP error suite
  alone, then in a self-cancelled, suspended filter called through both the
  adapter and Liquid directly inside the Vapor test executable. A plain Swift
  control and a separately built public Liquid-only Release executable both
  passed. A separate zero-dependency Swift Testing Release control with an async
  throwing self-cancelled callback also passed. Finally, a separate Liquid-only
  Swift Testing Release package passed the identical self-cancelled suspended
  Liquid filter test. These controls narrow the failing context to an interaction
  not reproduced in the smaller processes; they do not establish a runtime,
  compiler, Liquid or test-harness root cause. The native-engine Release run
  remains blocked; no
  cancellation or concurrency test is removed to obtain a pass.
  Liquid's owner additionally reproduced the failure under LLDB: Swift
  concurrency aborts in task deallocation, with the first symbolized application
  frame in the optimized test filter closure, called through
  `Renderer.applyCustomFilter`. This localizes the failure but does not identify
  whether code generation, the runtime or linkage is responsible. The raw
  backtrace is retained with the local logs.
  A report in [Swift issue #86204](https://github.com/swiftlang/swift/issues/86204)
  describes a similar abort with SwiftPM's legacy native build engine and a
  different result with swiftbuild. This is a hypothesis for comparison, not an
  established cause of this failure. A separate Liquid-only Swift Testing
  Release control using cancellation-aware `ContinuousClock.sleep(until:)`
  passed 1/1; its original `Task.sleep(for:)` counterpart also passed, so the
  control does not establish a fix. An isolated test-only patch for the real
  HTTP and both direct cancellation witnesses is retained but has not been
  executed; the original tests remain unchanged. After disk space was freed,
  an unsandboxed default-build-engine Release comparison passed the unchanged
  direct Liquid cancellation test (1/1), real TCP error suite (1 function,
  4 parameter cases), and complete suite (69/69 functions); all exited 0.
  Source and lock digests matched before and after. This comparison used the
  real pinned graph and original `Task.sleep(for:)` tests. The retained log
  records a warning about a pre-existing broken native-engine `release` symlink;
  the default build produced its executable under `scratch/out/Products/Release`.
  This shows a build-engine-dependent difference in this environment; it does
  not establish the root cause or a production-wide remedy. The native-engine
  failure and publication hold remain open.
- A separate public-only consumer initially compiled, linked and ran using the
  existing Debug object graph. Subsequently an independently built SwiftPM copy
  resolved, built and ran with its own scratch/cache and produced
  `RICH_PUBLIC_CONSUMER_OK`; all 31 pins match the adapter lock. The consumer
  started with that lock and used task-local repository mirrors, including the
  unpublished candidate, so it is not an online availability qualification.
- The full default-engine Debug ASan build was attempted, but manually stopped
  with SIGINT (shell exit 130) before tests when shared free space fell to
  approximately 1.5 GiB. Its partial log is retained; this is neither a
  sanitizer test failure nor a pass. After more space was made available, the
  same full Debug ASan suite completed under the default build engine: 69/69
  tests, exit 0, with matching source/lock digests before and after. Completed
  task-owned Release intermediates were reclaimed after preserving the
  executable and receipts. The unchanged one-dependency Collections TSan
  reproducer was also tried under the current toolchain: after a retained local
  URL-mapping failure and retry, resolution passed and instrumented compilation
  failed with the same lifetime-dependent `self` diagnostic before tests. Full
  Vapor TSan remains blocked and no race or root cause is inferred.
  A separate full-suite diagnostic applied the Liquid owner's proposed
  local-variable Deque source-shape change only inside a disposable Collections
  checkout. Its lock and adapter source matched the selected inputs, but the
  changed-source build exited 1 before tests at a second lifetime-dependent
  `self` diagnostic in `BasicContainers/RigidArray/RigidArray+Consumption.swift:175`.
  The patch remained present and the original dependency and owner locks were
  unchanged. This experiment is not qualification of the frozen graph.
  In a further separate private one-pin experiment, the Liquid owner applied
  analogous Deque and RigidArray source-shape changes; compilation then aborted
  in BasicContainers with `Invalid bitcast` / `Broken module found` before
  tests. Its patch and log are retained as diagnostics, not a proposed upgrade
  or a full-suite TSan result.
- An online external consumer for this adapter, actual
  Content-issued exposure/owner lifetimes and end-to-end qualification have not
  been completed on this branch. Full independent Liquid conformance, remote
  CI, minimum-runtime, performance and release decisions remain separate.

Local raw command logs, the original and selected locks, and source digests are
retained under the ignored `Return/Rich-Local-2026-10-30/` directory. They are
local evidence, not a public distribution packet. The rich API does not certify
Content provenance, safe HTML placement, response completion, or a single shared
Content/Liquid/encoder ledger. Host logging and error policy remain explicit.
