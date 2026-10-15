# Local evidence — control-tower research environment

Environment: Linux x86_64, Swift **6.2.1**, no outbound network in the code executor. The package target manifest requires Swift 6.4, so **the real dependency build was not executable in this environment**.

Executed checks:

- `swiftc -frontend -parse Sources/LiquidVapor/*.swift`: passed.
- `swiftc -typecheck -swift-version 6` against locally compiled, signature-compatible `Liquid` and `Vapor` probe modules: passed.
- `swiftc -typecheck -swift-version 6` for the source test modules (excluding the actual VaporTesting integration fixture): passed.
- Standalone executable smoke test against source-signature modules: passed ordinary models, optional omission, arrays, `UInt64.max` rejection, nonfinite rejection, duplicate encoded keys and template name lookup.
- **Swift Testing: 16 / 16 context-encoding and template-bundle tests passed in both Debug and Release** under local signature probes. See `Evidence/signature-debug-tests.log`, `Evidence/signature-release-tests.log`, and the reproducible script output.

Not executed: actual Vapor 5 / Swift-Liquid integration, `VaporTesting.withApp` route test, native Xcode 27 build, macOS26.2 runner workflow, source-aware HTML security tests against actual Liquid, full render cancellation, actual production error policies, sanitizer and EngineBench. These are Codex O0/O1 obligations.

The included `Development/SignatureProbe` is **not part of the production SwiftPM target**. Its stand-in `LiquidEngine` does not execute Liquid and its stand-in `Vapor` is not a real HTTP framework. Never treat its green tests as product conformance.
