# Source evidence register — reviewed 2026-10-16

**All APIs must be rechecked by Codex against the pinned exact revisions before qualification.** Links identify source evidence, not runtime incorporation.

## Swift-Liquid 1.3.1

Repository: <https://github.com/ThorFuchs/Swift-Liquid>  
Release: <https://github.com/ThorFuchs/Swift-Liquid/releases/tag/1.3.1>  
Commit: `fb81cf4ff01f1bf098ceb5fff65638b1271294e0` (release tag points to this commit).

Reviewed files: `Package.swift` (product `Liquid`), `Sources/Liquid/LiquidEngine.swift` (async typed model rendering, strictFilters and limits), `Sources/Liquid/LiquidTemplate.swift` (`Sendable` parsed source), `Sources/Liquid/LiquidValue.swift` (`LiquidValue`, `LiquidObject`, exact scalar key lookup), `Sources/Liquid/LiquidLimits.swift` (source/render capacities), `Documentation/Errors.md` (raising errors and recovery). `LiquidValue(json:)` is **not** used in this adapter.

## Vapor 5.0.0-beta.4

Repository: <https://github.com/vapor/vapor>  
Release: <https://github.com/vapor/vapor/releases/tag/5.0.0-beta.4>  
Commit: `88754c79b3bb298e2ff2765b092691aae8c757b1`.

Reviewed files: `Package.swift` (tools 6.4, macOS 26.2), `Sources/Vapor/View/ViewRenderer.swift` (`Sendable`, `for`, async `render`), `Sources/Vapor/View/View.swift` (Data-backed HTML View), `Sources/Vapor/Application.swift` (`ServiceConfiguration` at init), `Sources/Vapor/View/PlaintextRenderer.swift` (witness example), `Sources/VaporTesting/withApp.swift` (lifecycle/testing), `Tests/VaporTests/ViewTests.swift` (in-memory client assertion).

## Leaf precedent (research only)

Bootstrap research referenced `vapor/leaf` 4.5.2 and `vapor/leaf-kit` 1.14.3 as Vapor 4-generation packages; they are architecture references for pluggable template sources, compiled caches, Encodable contexts and contextual safety. Do **not** directly copy their Vapor-4 `app.views.use` or `req.view` APIs into the Vapor 5 adapter. Their parser/template language is distinct from Shopify Liquid and is not included as a dependency.

## Local validation evidence

Historical seed: Swift 6.2.1 Linux compiler; `swiftc -frontend -parse` source/test syntax; signature-compatible `Liquid` and `Vapor` modules used to typecheck the source/Swift Testing tests and execute a smoke test for the bounded `Encodable` bridge. This is not a real upstream dependency build, complete semantically equivalent shim, or performance qualification. See `Evidence/`.

O0.5 native evidence: exact pinned dependencies, successful normal root resolution, actual compiler protocol witnesses, full Swift 6.4 Debug/Release builds and 57/57 tests in nine suites each, independent public consumer, and in-memory/live HTTP fixtures. See `Documentation/Qualification/O0_5/STATUS.md` and `Evidence/O0_5-2026-10-16/FINAL_NATIVE_VERIFICATION.json`. The selected toolchain and the remaining limits are explicit; historical shims are not used as qualification.
