// Swift 6.4 public consumer. The caller owns the application's service lifecycle.
import LiquidVapor
import Vapor

struct Greeting: Encodable, Sendable { let name: String }

public func makeExampleApplication(environment: Environment = .development) throws -> Application {
    let sourceBundle = try LiquidVaporTemplates([
        .init("greeting", "<h1>Hello, {{ name | escape }}!</h1>")
    ])
    let renderer = LiquidVaporRenderer(
        engine: .init(strictFilters: true),
        templates: sourceBundle
    )
    let services = Application.ServiceConfiguration(viewRenderer: .provided(renderer))
    let app = try Application(environment, services: services)
    app.get("greeting") { req async throws -> View in
        try await app.viewRenderer.for(req).render("greeting", Greeting(name: "Ada"))
    }
    return app
}
