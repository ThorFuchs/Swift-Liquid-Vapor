# Working in Swift-Liquid-Vapor

`LiquidVapor` is a small opt-in adapter. This is the Vapor 4 line (branch `vapor4`, `1.x`): Shopify Liquid templates from [Swift-Liquid](https://github.com/ThorFuchs/Swift-Liquid) as Vapor 4 views. It is meant as a contribution to the Swift on Server community, an option next to Leaf, not a replacement.

## Build and test

```sh
swift build
swift test
```

A change is done when its tests exist, `swift test` passes and CI is green on Linux and macOS. Do not create evidence folders, dossiers, receipts or manifests; CI and tests are the evidence.

## Rules

- **Package boundary:** one library product, `LiquidVapor`; direct dependencies are Swift-Liquid and Vapor only. A new dependency needs an ADR.
- **Versions:** depend on version ranges (`from:`), not exact pins, so consumers can resolve together with their other packages (for example Swift-JSON-Vapor).
- **Platforms:** Linux first, macOS 15. No iOS, tvOS, watchOS, visionOS or WebAssembly.
- **Same tests on both lines:** `Tests/LiquidVaporTests/Vapor4TestSupport.swift` maps the Vapor 5 test helpers (`withApp`, `app.testing`, `View.bytes`) to Vapor 4, so ported tests stay close to `main`.
- **Liquid semantics:** this is an adapter, not a Liquid engine. Output, escaping, numbers and errors are Swift-Liquid's. Output is not HTML-escaped automatically; templates use `| escape`.
- **No implicit data or I/O:** request data never reaches templates unless the application encodes it; the adapter never reads files or the network. Templates are an explicit, immutable bundle.
- **Errors:** native Liquid errors, adapter admission errors and cancellation stay distinct. A failed render never returns a partial view.
- **Concurrency:** Swift 6 language mode, strict concurrency, no `@unchecked Sendable`.
- **Decisions:** short ADRs in `Documentation/Decisions/`, only for public API, dependency or platform changes.
- **Versioning:** SemVer tags without `v` prefix; major tracks the Vapor major: `main` = Vapor 5 = `2.x` (`2.0.0-beta.N` while Vapor 5 is beta), `vapor4` = Vapor 4 = `1.x`. Fix on `main` first, then port to `vapor4` (ADR-006).
- **Owner approval:** don't push to `main`, tag, publish or open upstream issues/PRs at Vapor or Swift-Liquid without the owner's approval.
