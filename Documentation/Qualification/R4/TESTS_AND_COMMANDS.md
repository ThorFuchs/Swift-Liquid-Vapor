# R4 affected host rerun — 16 October 2026

Shipping root unchanged: R2 62/62 Debug, Release and full ASan receipts are historical. R4 does not rerun or combine root and host counts.

| R4 host lane | Exit | Tests/suites | Seconds |
| --- | --- | --- | --- |
| host-debug-final | 0 | 6/3 | 83.82 |
| host-release-final | 0 | 6/3 | 318.38 |
| host-address-final | 0 | 6/3 | 112.22 |

Each host lane retains all five original R2 test functions plus one existing R3 three-environment composition test. Per lane: 78 original failure vectors + 90 existing composition failure vectors = 168 closed JSON captures. Across three lanes: 504 captures (270 composition, 234 original regressions). These are HTTP vectors, not test-function counts. Additional per lane: three HEAD, three preflight, three authenticated success checks, exact raw/escaped HTML consumer, suspended cancellation and 17 overlapping requests (16 successes/one failure).

Existing composition tests verify 32 existing-layer side effects per environment, real sessions/auth.require, fixed CORS/preflight, Basic/Bearer, 405 Allow, 429 rate/retry, 503 retry, returned/thrown failures, inner default ErrorMiddleware, unsupported 418/302 and 405-without-Allow. Closed logging captures 34 typed messages per environment (31 terminal failures including HEAD, two authentication audits, one audit denial), correlated by generated request ID; raw ambient logs are suppressed. Native tests assert no synthetic secret reaches tested bodies/headers/log sink. The scanner verifies no sentinel prefixes in final native output. Success responses remain host-trusted, not generally scrubbed.

All operations use reviewed Swift 6.4, Xcode 27.2 compiler/SDK 27.2 on macOS 27.0 arm64, warm task-private profiles, strict concurrency and warnings-as-errors, frozen complete locks. Exact selection binary hashes, source before/after and exit evidence are in each lane attestation/command JSON. ASan object/runtime audit is separate. No external CI, TSan execution or 26.2 runtime claim.

## Every R4 native attempt

- `host-address-final` exit 0, 112.22 seconds; timeout=False, resource_stop=False.
- `host-debug-final` exit 0, 83.82 seconds; timeout=False, resource_stop=False.
- `host-release-final` exit 0, 318.38 seconds; timeout=False, resource_stop=False.

R4 changes consumer README prose only and reruns these lanes because the direct V1 request explicitly requires host Debug/Release/ASan after documentation changes. Host source/test bytes, root bytes, pins and runtime policy are unchanged from R3. These are six existing test functions re-executed, not new functions; old R3 runs are not relabeled. The original R3 compiler failures, invalidated Release and source snapshots remain immutable in the retained archive, not rerun in R4. No new CI surrogate, cold resolution, TSan diagnostic or minimum-runtime run is performed.

## Exact native commands

```sh
/Users/thorfuchs/Library/Developer/Toolchains/swift-6.4.0-RELEASE.xctoolchain/usr/bin/swift test --package-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/Development/R2-HostPolicy --scratch-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/scratch --cache-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/cache --config-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/configuration --security-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/security --manifest-cache local --disable-automatic-resolution -c debug --jobs 2 --sanitize address -Xswiftc -strict-concurrency=complete -Xswiftc -warnings-as-errors
```

```sh
/Users/thorfuchs/Library/Developer/Toolchains/swift-6.4.0-RELEASE.xctoolchain/usr/bin/swift test --package-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/Development/R2-HostPolicy --scratch-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/scratch --cache-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/cache --config-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/configuration --security-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/security --manifest-cache local --disable-automatic-resolution -c debug --jobs 2 -Xswiftc -strict-concurrency=complete -Xswiftc -warnings-as-errors
```

```sh
/Users/thorfuchs/Library/Developer/Toolchains/swift-6.4.0-RELEASE.xctoolchain/usr/bin/swift test --package-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/Development/R2-HostPolicy --scratch-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/scratch --cache-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/cache --config-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/configuration --security-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/security --manifest-cache local --disable-automatic-resolution -c release --jobs 2 -Xswiftc -strict-concurrency=complete -Xswiftc -warnings-as-errors
```

Static preparation note: an initial clean-tree assertion was placed after creating an untracked R4 receipt and refused with exit 1. The initial clean observation and all 28 frozen native input hashes were verified separately; BASELINE_CAPTURE_NOTE.json records the repair. This was not a native build/test failure. Original R3 failures and its source-invalidated attempt remain unchanged in the retained archive.
