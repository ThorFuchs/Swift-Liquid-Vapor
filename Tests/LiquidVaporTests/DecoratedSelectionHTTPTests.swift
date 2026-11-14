// Candidate-specific diagnostic: checks d720's decorated-string selection
// across the public LiquidVapor API and actual Vapor TCP response.
import Foundation
import Liquid
import LiquidVapor
import Testing
import Vapor
import VaporTesting

@Suite("Reconciled rich system selection over HTTP")
struct DecoratedSelectionHTTPTests {
    @Test func whereSelectsPrimaryAndRetainsAdmittedWrapper() async throws {
        let descriptor = try LiquidSystemDescriptor([.init("title", .text("Title"))])
        let identity = try LiquidSystemPolicyIdentity(role: "fixture", bytes: [1], context: .htmlTextV1)
        let child: LiquidSystemValue = .decorated(.init(
            primary: .ordinary(.string("source")), descriptor: descriptor,
            htmlText: .qualified("A &amp; B", identity)))
        let environment = try LiquidSystemEnvironment([.init("items", .array([child]))])
        let templates = try LiquidVaporExactTemplates([
            .init("root", "{% assign found = items | where: 'our' | first %}{{ found.$descriptor.title }}|{{ found.$htmlText }}")
        ], syntaxMode: .strict2, extensionProfile: .closedSystemV1)
        let renderer = LiquidVaporExactRenderer(templates: templates)
        try await withApp(services: .init(viewRenderer: .provided(renderer))) { app in
            app.get("selection") { _ async throws -> View in
                try await renderer.renderRich("root", environment: environment)
            }
            try await app.testing(.running) { client in
                let response = try await client.get("/selection")
                #expect(response.status.code == 200)
                #expect(response.headers.contentType == .html)
                #expect(try await response.body.data() == Data("Title|A &amp; B".utf8))
            }
        }
    }
}
