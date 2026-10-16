# R2 native qualification — 16 October 2026

| Lane | Exit | Tests | Wall seconds |
|---|---:|---|---:|
| host-debug-qualified | 0 | Test run with 5 tests in 2 suites passed after 0.143 seconds. | 78.74 |
| host-release-qualified | 0 | Test run with 5 tests in 2 suites passed after 0.082 seconds. | 221.38 |
| host-address-final | 0 | Test run with 5 tests in 2 suites passed after 0.312 seconds. | 482.97 |
| root-debug-final | 0 | Test run with 62 tests in 12 suites passed after 0.097 seconds. | 136.8 |
| root-release-accepted | 0 | Test run with 62 tests in 12 suites passed after 0.069 seconds. | 257.9 |
| root-address-final | 0 | Test run with 62 tests in 12 suites passed after 0.296 seconds. | 283.46 |

All root lanes use the same unchanged 21-file R1 source/test/fixture input map,
snapshot `86d0aeae1e7db66c4650bd313e6c492a273814e8cbea77e4a0528200f4520b55`.
All three final host lanes use the same six-file host input map. Each source map
and generated lock is recorded before/after the command and rechecked by this
summary. Native tests include compilation under strict concurrency and
warnings-as-errors. Actual ASan object/runtime receipts are separate.

Host matrix: 26 responses × three application environments × three native lanes
= **234 recorded failure responses**. These are vectors, not 234 test functions.
Post-run decoding also validates every captured response's exact closed JSON
bytes and three-key schema, excluding additional/escaped private body fields.
Full host stdout/stderr is additionally checked for both synthetic-secret
prefixes, including attempted raw ambient logger messages and metadata.
Each lane additionally runs 17 overlapping TCP operations, suspended typed
cancellation and the two successful raw/escaped greeting routes. Original root
62 tests, including 17-operation isolation, remain unchanged and pass.

Warm, task-private R1 profiles were deliberately reused. This is fresh local R2
execution, not a cold resolver or external CI witness. Root graph was not resolved
again. The new host package generated its own lock normally; its 31 complete
identity/location/revision/version pin records exactly match root. Its originHash
differs because the root manifest differs.

TSan: **BLOCKED, tests 0**, carried forward from verified unchanged R1 evidence
and one-pin controls. No pointless rerun, waiver, suppression or pin/toolchain
change. macOS 26.2: **NOT_EXECUTED**, actual host 27.0 arm64/selected SDK 27.2.
External CI: **BLOCKED**, no configured remote/run ID. No race-free, stable Vapor
or minimum-runtime support is inferred.

Failure history: three host test-build attempts failed before tests (missing
Logging import; missing HTTPTypes import; String concatenation instead of URI
interpolation). The repaired native source and exact pre-repair bytes are
SHA-verified in HOST_PRIOR_SOURCE_SNAPSHOTS.zip. The earlier five-test Debug pass
precedes the added framework auth.require 401 witness; final lanes above include
it. The initial local YAML expression parser SyntaxError was repaired without
relaxing the workflow. Negative toolchain controls intentionally exit 2 before
SwiftPM spawn. All native failure logs/launch waits remain retained. One initial
negative-control attempt hit the owned-operation lock and its captured stderr
was not persisted before the harness assertion; that limitation is recorded and
the later completed conflict control is retained. Immutable R1 ZIP
retains its earlier failures, disk stops, resolver stalls and metadata caveats.
The first Release host run stopped at the enforced 1 GiB disk reserve (exit 125,
before tests). Completed task-owned old caches were hashed and reclaimed; the
separate accepted Release receipt is retained without overwriting the stop.
The first root Release run also stopped at the disk reserve before tests; the
accepted retry uses two compiler jobs. Runtime test/request concurrency is
unchanged. Earlier successful host Debug/Release source snapshots are retained
before final review narrowed unsupported 405 to the unclassified-error policy;
final host lanes all use that same reviewed source.
