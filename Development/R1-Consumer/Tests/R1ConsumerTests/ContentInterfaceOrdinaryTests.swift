// SPDX-License-Identifier: Apache-2.0
// Ordinary public-API witnesses only. No Content handles or rich-value substitutes.
import Foundation
import LiquidVapor
import Testing
import Vapor
import VaporTesting

@Suite("Content interface: existing ordinary APIs only")
struct ContentInterfaceOrdinaryTests {
    struct Model: Encodable, Sendable { let value: String }

    @Test func ordinaryEncodableAndDirectObjectServeRealTCP() async throws {
        let bundle = try LiquidVaporTemplates([
            .init("root", "{{ value }}|{{ value | escape }}|{% render 'p', value: value %}"),
            .init("p", "{{ value }}")
        ], syntaxMode: .strict2)
        let renderer = LiquidVaporRenderer(engine: .init(strictFilters: true, referenceTime: Date(timeIntervalSince1970: 0)), templates: bundle)
        try await withApp(services: .init(viewRenderer: .provided(renderer))) { app in
            app.get("encoded") { request async throws -> View in
                try await app.viewRenderer.for(request).render("root", Model(value: "<A>&"))
            }
            app.get("direct") { _ async throws -> View in
                try await renderer.renderLiquid("root", context: .init([.init("value", .string("<A>&"))]))
            }
            try await app.testing(.running) { client in
                for route in ["/encoded", "/direct"] {
                    let response = try await client.get(URI(string: route))
                    #expect(response.status.code == 200)
                    #expect(response.headers.contentType == .html)
                    #expect(try await response.body.data() == Data("<A>&|&lt;A&gt;&amp;|<A>&".utf8))
                }
            }
        }
    }

    @Test func exactOrdinaryMembersAreDistinctButTemplateNamesStillAlias() async throws {
        let bundle = try LiquidVaporTemplates([
            .init("root", "{{ article['é'] }}|{{ article['e\u{301}'] }}|{{ article['K'] }}|{{ article['K'] }}"),
            .init("K", "canonical-template-alias")
        ])
        let renderer = LiquidVaporRenderer(templates: bundle)
        let view = try await renderer.renderLiquid("root", context: .init([.init("article", .object(.init([
            .init("é", .string("A")), .init("e\u{301}", .string("B")),
            .init("K", .string("C")), .init("K", .string("D"))
        ])))]))
        #expect(view.data == Data("A|B|C|D".utf8))
        // This observes the existing limitation. It is not exact-name acceptance.
        let aliased = try await renderer.renderLiquid("K", context: .init())
        #expect(aliased.data == Data("canonical-template-alias".utf8))
    }

    @Test func qualifiedLookingBytesStayOrdinaryAndDollarIsNotAnExtension() async throws {
        for payload in ["A &amp;amp; B", "&lt;b&gt;O&#39;Reilly&lt;/b&gt;", "<p>A &amp; B</p>"] {
            let renderer = LiquidVaporRenderer(templates: try .init([.init("root", "{{ value }}")]))
            let result = try await renderer.renderLiquid("root", context: .init([.init("value", .string(payload))]))
            #expect(result.data == Data(payload.utf8))
        }
        // Same bytes do not attach a descriptor, provenance or trusted HTML slot.
        #expect(throws: (any Error).self) {
            _ = try LiquidVaporTemplates([.init("root", "{{ article.$html }}")], syntaxMode: .strict2)
        }
    }

    @Test func ordinaryLimitsAndCancellationRemainTerminal() async throws {
        let renderer = LiquidVaporRenderer(engine: .init(limits: .init(outputBytes: 3)), templates: try .init([.init("root", "prefix{{ value }}")]))
        await #expect(throws: (any Error).self) {
            _ = try await renderer.renderLiquid("root", context: .init([.init("value", .string("late"))]))
        }
        let task = Task {
            withUnsafeCurrentTask { $0?.cancel() }
            return try await renderer.renderLiquid("root", context: .init())
        }
        await #expect(throws: CancellationError.self) { _ = try await task.value }
    }
}
