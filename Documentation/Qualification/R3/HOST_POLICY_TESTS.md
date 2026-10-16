# R3 native host qualification — 16 October 2026

Shipping root unchanged: R2 62/62 Debug, Release and full ASan receipts are historical. R3 does not rerun or combine root and host counts.

| New host lane | Exit | Tests/suites | Seconds |
| --- | --- | --- | --- |
| host-debug-final | 0 | 6/3 | 74.03 |
| host-release-qualified | 0 | 6/3 | 182.86 |
| host-address-final | 0 | 6/3 | 74.61 |

Each host lane retains all five original R2 test functions plus one new three-environment composition test. Per lane: 78 original failure vectors + 90 new composition failure vectors = 168 closed JSON captures. Across three lanes: 504 captures (270 new composition, 234 original regressions). These are HTTP vectors, not test-function counts. Additional per lane: three HEAD, three preflight, three authenticated success checks, exact raw/escaped HTML consumer, suspended cancellation and 17 overlapping requests (16 successes/one failure).

New composition tests verify 32 existing-layer side effects per environment, real sessions/auth.require, fixed CORS/preflight, Basic/Bearer, 405 Allow, 429 rate/retry, 503 retry, returned/thrown failures, inner default ErrorMiddleware, unsupported 418/302 and 405-without-Allow. Closed logging captures 34 typed messages per environment (31 terminal failures including HEAD, two authentication audits, one audit denial), correlated by generated request ID; raw ambient logs are suppressed. Native tests assert no synthetic secret reaches tested bodies/headers/log sink. The scanner verifies no sentinel prefixes in final native output. Success responses remain host-trusted, not generally scrubbed.

All operations use reviewed Swift 6.4, Xcode 27.2 compiler/SDK 27.2 on macOS 27.0 arm64, warm task-private profiles, strict concurrency and warnings-as-errors, frozen complete locks. Exact selection binary hashes, source before/after and exit evidence are in each lane attestation/command JSON. ASan object/runtime audit is separate. No external CI, TSan execution or 26.2 runtime claim.

## Every native attempt (SwiftPM process exits; invalidated Release wrapper exit 1 recorded separately)

- `host-address-final` exit 0, 74.61 seconds; timeout=False, resource_stop=False.
- `host-debug-1` exit 1, 72.58 seconds; timeout=False, resource_stop=False.
- `host-debug-2` exit 1, 7.12 seconds; timeout=False, resource_stop=False.
- `host-debug-3` exit 0, 10.15 seconds; timeout=False, resource_stop=False.
- `host-debug-final` exit 0, 74.03 seconds; timeout=False, resource_stop=False.
- `host-release-final` exit -2, 88.94 seconds; timeout=False, resource_stop=False.
- `host-release-qualified` exit 0, 182.86 seconds; timeout=False, resource_stop=False.

First compiler failure: capture logger used deprecated old LogHandler method; second: fixture assumed OPTIONS convenience API. Both reached compilation and executed zero tests. Exact seven-file failed source maps/ZIPs and full compiler logs are preserved. A queued Release launch overlapped final source review; it was stopped with SIGINT, source-before/after differ, and it is INVALIDATED, never counted as qualification. See RELEASE_SOURCE_TRANSITION.json. Corrected fixtures use pinned log(event:) and Client.send(.options/.head). Debug-3 then passed six tests; its source is preserved. Final source review required explicit host challenge policy (no default) and rejects non-2xx interim statuses. Debug was rerun after those changes; final sources are identical across accepted lanes.

## Exact native commands

```sh
/Users/thorfuchs/Library/Developer/Toolchains/swift-6.4.0-RELEASE.xctoolchain/usr/bin/swift test --package-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/Development/R2-HostPolicy --scratch-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/scratch --cache-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/cache --config-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/configuration --security-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/security --manifest-cache local --disable-automatic-resolution -c debug --jobs 2 --sanitize address -Xswiftc -strict-concurrency=complete -Xswiftc -warnings-as-errors
```

```sh
/Users/thorfuchs/Library/Developer/Toolchains/swift-6.4.0-RELEASE.xctoolchain/usr/bin/swift test --package-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/Development/R2-HostPolicy --scratch-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/scratch --cache-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/cache --config-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/configuration --security-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/security --manifest-cache local --disable-automatic-resolution -c debug --jobs 2 -Xswiftc -strict-concurrency=complete -Xswiftc -warnings-as-errors
```

```sh
/Users/thorfuchs/Library/Developer/Toolchains/swift-6.4.0-RELEASE.xctoolchain/usr/bin/swift test --package-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/Development/R2-HostPolicy --scratch-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/scratch --cache-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/cache --config-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/configuration --security-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/security --manifest-cache local --disable-automatic-resolution -c debug --jobs 2 -Xswiftc -strict-concurrency=complete -Xswiftc -warnings-as-errors
```

```sh
/Users/thorfuchs/Library/Developer/Toolchains/swift-6.4.0-RELEASE.xctoolchain/usr/bin/swift test --package-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/Development/R2-HostPolicy --scratch-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/scratch --cache-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/cache --config-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/configuration --security-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/security --manifest-cache local --disable-automatic-resolution -c debug --jobs 2 -Xswiftc -strict-concurrency=complete -Xswiftc -warnings-as-errors
```

```sh
/Users/thorfuchs/Library/Developer/Toolchains/swift-6.4.0-RELEASE.xctoolchain/usr/bin/swift test --package-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/Development/R2-HostPolicy --scratch-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/scratch --cache-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/cache --config-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/configuration --security-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/security --manifest-cache local --disable-automatic-resolution -c debug --jobs 2 -Xswiftc -strict-concurrency=complete -Xswiftc -warnings-as-errors
```

```sh
/Users/thorfuchs/Library/Developer/Toolchains/swift-6.4.0-RELEASE.xctoolchain/usr/bin/swift test --package-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/Development/R2-HostPolicy --scratch-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/scratch --cache-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/cache --config-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/configuration --security-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/security --manifest-cache local --disable-automatic-resolution -c release --jobs 2 -Xswiftc -strict-concurrency=complete -Xswiftc -warnings-as-errors
```

```sh
/Users/thorfuchs/Library/Developer/Toolchains/swift-6.4.0-RELEASE.xctoolchain/usr/bin/swift test --package-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/Development/R2-HostPolicy --scratch-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/scratch --cache-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/cache --config-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/configuration --security-path /Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/R1-2026-10-16/consumer/security --manifest-cache local --disable-automatic-resolution -c release --jobs 2 -Xswiftc -strict-concurrency=complete -Xswiftc -warnings-as-errors
```

