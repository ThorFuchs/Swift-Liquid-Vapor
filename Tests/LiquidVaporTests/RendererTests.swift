// SPDX-License-Identifier: Apache-2.0
import Foundation
import Liquid
import Testing
import Vapor

@testable import LiquidVapor

@Suite("Vapor 4 ViewRenderer adapter")
struct RendererTests {
    struct Model: Encodable, Sendable { let name: String }

    @Test func rendersEncodedModelWithExplicitEscaping() async throws {
        let bundle = try LiquidVaporTemplates([.init("hello", "Hello {{ name | escape }}!")])
        let renderer = LiquidVaporRenderer(templates: bundle)
        let response = try await renderer.render("hello", Model(name: "<Ada>"))
        #expect(String(decoding: response.bytes, as: UTF8.self) == "Hello &lt;Ada&gt;!")
    }

    @Test func doesNotImplicitlyEscapeLiquidOutput() async throws {
        let bundle = try LiquidVaporTemplates([.init("raw", "{{ name }}")])
        let view = try await LiquidVaporRenderer(templates: bundle).render("raw", Model(name: "<b>Ada</b>"))
        #expect(String(decoding: view.bytes, as: UTF8.self) == "<b>Ada</b>")
    }

    @Test func requestScopedMethodUsesImmutableRendererWithoutLeakingRequest() async throws {
        let bundle = try LiquidVaporTemplates([.init("hello", "Hi {{ name }}")])
        let renderer = LiquidVaporRenderer(templates: bundle)
        try await withApp { app in
            let requestScoped: any ViewRenderer = renderer.for(Request(application: app, on: app.eventLoopGroup.next()))
            let response = try await requestScoped.render("hello", Model(name: "Ada"))
            #expect(String(decoding: response.bytes, as: UTF8.self) == "Hi Ada")
        }
    }

    @Test func concurrentIndependentRequests() async throws {
        let bundle = try LiquidVaporTemplates([.init("hello", "{{ name }}")])
        let renderer = LiquidVaporRenderer(templates: bundle)
        var seen = Set<String>()
        try await withThrowingTaskGroup(of: String.self) { group in
            for i in 0..<16 {
                group.addTask {
                    let view = try await renderer.render("hello", Model(name: "user\(i)"))
                    return String(decoding: view.bytes, as: UTF8.self)
                }
            }
            for try await value in group { seen.insert(value) }
        }
        #expect(seen.count == 16)
    }

    @Test func rendererExposesLiquidFailuresNotSuccessView() async throws {
        let bundle = try LiquidVaporTemplates([.init("bad", "{{ name | nonexistent_filter }}")])
        let renderer = LiquidVaporRenderer(engine: .init(strictFilters: true), templates: bundle)
        await #expect(throws: (any Error).self) {
            try await renderer.render("bad", Model(name: "Ada"))
        }
    }
}
