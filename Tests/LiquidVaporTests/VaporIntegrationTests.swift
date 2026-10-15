// SPDX-License-Identifier: Apache-2.0
import Liquid
import LiquidVapor
import Testing
import Vapor
import VaporTesting

@Suite("Vapor 5 app initialization and HTTP integration")
struct VaporIntegrationTests {
    struct User: Encodable, Sendable { let name: String }

    @Test func appServiceConfigurationRendersViews() async throws {
        let templates = try LiquidVaporTemplates([
            .init("hello", "<p>Hello {{ name | escape }}!</p>")
        ])
        let renderer = LiquidVaporRenderer(templates: templates)
        let services = Application.ServiceConfiguration(viewRenderer: .provided(renderer))
        try await withApp(services: services) { app in
            app.get("hello") { req async throws -> View in
                try await app.viewRenderer.for(req).render("hello", User(name: "<Ada>"))
            }
            try await app.testing { client in
                let response = try await client.get("/hello")
                #expect(response.status.code == 200)
                #expect(response.headers.contentType == .html)
                try #expect(await response.body.requireString() == "<p>Hello &lt;Ada&gt;!</p>")
            }
        }
    }
}
