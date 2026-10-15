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

    @Test func concurrentRoutesAndRequestSecrets() async throws {
        let templates = try LiquidVaporTemplates([
            .init("isolated", "{{ name }}|{{ request }}|{{ headers }}|{{ cookie }}|{{ authorization }}")
        ])
        let services = Application.ServiceConfiguration(
            viewRenderer: .provided(LiquidVaporRenderer(templates: templates)))
        try await withApp(services: services) { app in
            app.get("isolated", ":name") { req async throws -> View in
                try await app.viewRenderer.for(req).render(
                    "isolated", User(name: req.parameters.get("name") ?? "missing"))
            }
            app.get("missing") { req async throws -> View in
                try await app.viewRenderer.for(req).render("not-present", User(name: "private"))
            }
            try await app.testing { client in
                let values = try await withThrowingTaskGroup(of: String.self, returning: Set<String>.self) { group in
                    for i in 0..<16 {
                        group.addTask {
                            let response = try await client.get(
                                "/isolated/user\(i)", headers: [.authorization: "secret", .cookie: "session=secret"])
                            #expect(response.status.code == 200)
                            #expect(response.headers.contentType == .html)
                            return try await response.body.requireString()
                        }
                    }
                    var values = Set<String>()
                    for try await value in group { values.insert(value) }
                    return values
                }
                #expect(values == Set((0..<16).map { "user\($0)||||" }))
                let failure = try await client.get("/missing")
                #expect(failure.status.code == 500)
                _ = try await failure.body.requireString()
            }
        }
    }
}
