// SPDX-License-Identifier: Apache-2.0
import LiquidVapor
import Logging
import Vapor

/// Scoped logger, application and shutdown. Tests use a scoped live TCP server.
public func withPolicyExample(
    environment: Environment = .production,
    export: @escaping @Sendable (PublicErrorEvent) -> Void,
    operation: (Application) async throws -> Void
) async throws {
    struct Greeting: Encodable { let name: String }
    let renderer = try LiquidVaporRenderer(templates: .init([
        .init("hello", "<h1>Hello, {{ name | escape }}!</h1>"),
    ]))
    try await withLogger(HostErrorPolicy.logger()) { _ in
        let app = try Application(environment, services: .init(viewRenderer: .provided(renderer)))
        app.middleware = HostErrorPolicy.pipeline(reviewed: [], metadata: { _, _ in .init(challenge: .bearer) }, export: export)
        app.get("hello") { request async throws -> View in
            try await app.viewRenderer.for(request).render("hello", Greeting(name: "<Ada>"))
        }
        do {
            try await operation(app)
        } catch {
            try await app.shutdown()
            throw error
        }
        try await app.shutdown()
    }
}
