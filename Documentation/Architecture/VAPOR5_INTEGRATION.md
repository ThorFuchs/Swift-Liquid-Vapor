# Vapor 5 ViewRenderer integration — exact inspected API

Pinned Vapor 5.0.0-beta.4 public API:

```swift
public protocol ViewRenderer: Sendable {
    func `for`(_ request: Request) -> any ViewRenderer
    func render(_ name: String, _ context: some Encodable) async throws -> View
}
```

`Application` defines `ServiceConfiguration(viewRenderer: ServiceOptionType<any ViewRenderer> = .default, ...)`. Construct a new app with `.provided(renderer)` and use `app.viewRenderer.for(request).render(...)`. Vapor 5 `View` contains `Data`, responds with HTML content type and is `Sendable`.

**Do not** copy the Vapor 4 examples `app.views.use(.leaf)` or `req.view.render` into the new package. Vapor 4's Leaf integration is not evidence that those APIs exist in Vapor 5.

## Lifecycle and request scope

`LiquidVaporRenderer` is immutable and `Sendable`: shared engine, parsed bundle and encoder configuration. `for(request)` intentionally returns `self` without retaining or decoding the request. Ordinary handler code explicitly supplies the model. Future request-scoped additions must project only designated safe data through a clearly typed policy; never automatically expose cookies/auth/session/route headers.

`render` stages: cancellation → named-root lookup → trusted `Encodable` → checked `LiquidObject` → `LiquidEngine.render(parsed,context:templates:)` → cancellation → UTF-8 Data → final cancellation → `View`.

The output `Data` allocation is separate from LiquidEngine's internal string representation; do not claim a zero-copy renderer. Vapor serializes as `text/html` and is free to apply HTTP encoding/compression beyond the library boundary. HTML injection safety belongs to template use of escaping filters and explicit application policy.

## App example

```swift
let templates = try LiquidVaporTemplates([.init("welcome", "<p>{{ name | escape }}</p>")])
let viewRenderer = LiquidVaporRenderer(templates: templates)
let services = Application.ServiceConfiguration(viewRenderer: .provided(viewRenderer))
let app = try Application(.development, services: services)
app.get("welcome") { req async throws -> View in
    try await app.viewRenderer.for(req).render("welcome", MyModel(name: "Ada"))
}
```

This uses synchronous configuration at initialization, followed by async rendering, consistent with beta4 source. The `VaporIntegrationTests` fixture exercises an in-memory client via `VaporTesting.withApp` when built natively.

## Compatibility gates

- Strict Swift 6 `Sendable` protocol witness and package builds in Debug/Release.
- App initialization with `.provided` and response returns HTTP 200, `text/html`, exact bytes.
- Request cancellation and repeated concurrent requests preserve isolation.
- Vapor 5 beta API changes are reviewed and recorded as upstream pins change.
- No request-time filesystem scanning or fetching.
