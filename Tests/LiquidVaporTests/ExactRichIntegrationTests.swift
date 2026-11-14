// SPDX-License-Identifier: Apache-2.0
import Foundation
import Liquid
import LiquidVapor
import Testing
import Vapor
import VaporTesting

private enum RichHTTPFixtureError: Error { case timeout, missingHeaders }

private actor RichHTTPRendezvous {
    private var arrivals = 0
    private var departures = 0
    private(set) var maximumOverlap = 0

    func arrive() async throws {
        arrivals += 1
        maximumOverlap = max(maximumOverlap, arrivals - departures)
        let deadline = ContinuousClock.now.advanced(by: .seconds(10))
        while arrivals < 16 {
            guard ContinuousClock.now < deadline else { throw RichHTTPFixtureError.timeout }
            try await Task.sleep(for: .milliseconds(5))
        }
        departures += 1
    }
}

@Suite("Exact registry and explicit rich Vapor rendering")
struct ExactRichIntegrationTests {
    private struct Model: Encodable, Sendable { let name: String }

    private func rich(_ text: String = "A &amp;amp; B") throws -> LiquidSystemEnvironment {
        let descriptor = try LiquidSystemDescriptor([.init("title", .text("Title"))])
        let identity = try LiquidSystemPolicyIdentity(role: "fixture", bytes: [1], context: .htmlTextV1)
        let article: LiquidSystemValue = .decorated(.init(
            primary: .ordinary(.string("ordinary")), descriptor: descriptor,
            htmlText: .qualified(text, identity)))
        return try LiquidSystemEnvironment([.init("article", article)])
    }

    @Test func exactRootAndNestedPartialIdentity() async throws {
        let bundle = try LiquidVaporExactTemplates([
            .init("é", "one {% render 'é-part' %}"),
            .init("e\u{301}", "two {% render 'e\u{301}-part' %}"),
            .init("é-part.liquid", "C"), .init("e\u{301}-part.liquid", "D"),
            .init("K", "letter"), .init("K", "kelvin"),
            .init("card", "base"), .init("card.liquid", "suffix")
        ])
        let renderer = LiquidVaporExactRenderer(templates: bundle)
        for (name, expected) in [("é", "one C"), ("e\u{301}", "two D"),
                                 ("K", "letter"), ("K", "kelvin"),
                                 ("card", "base"), ("card.liquid", "suffix")] {
            let view = try await renderer.render(name, Model(name: "unused"))
            #expect(view.data == Data(expected.utf8))
        }
        #expect(throws: LiquidVaporError.emptyTemplateName) { try bundle.template(named: "") }
        #expect(throws: (any Error).self) {
            try LiquidVaporExactTemplates([.init("duplicate", "x"), .init("duplicate", "y")])
        }
        #expect(throws: LiquidVaporError.invalidTemplateName("../private")) {
            try bundle.template(named: "../private")
        }
        #expect(throws: LiquidVaporError.templateSourceCapacityExceeded) {
            try LiquidVaporExactTemplates([.init("root", "12345")], limits: .init(sourceBytes: 9))
        }
    }

    @Test func richBytesErrorsProfilesAndCancellation() async throws {
        let bundle = try LiquidVaporExactTemplates([
            .init("root", "{{ article.$htmlText }}|{% render 'part' with article as value %}"),
            .init("part.liquid", "{{ value.$descriptor.title }}"),
            .init("unavailable", "prefix{{ article.$plain }}suffix")
        ], extensionProfile: .closedSystemV1)
        let renderer = LiquidVaporExactRenderer(templates: bundle)
        let view = try await renderer.renderRich("root", environment: rich())
        #expect(view.data == Data("A &amp;amp; B|Title".utf8))
        await #expect(throws: LiquidSystemError.self) {
            try await renderer.renderRich("unavailable", environment: rich())
        }
        await #expect(throws: LiquidVaporExactError.incompatibleTemplateProfile) {
            try await renderer.render("root", Model(name: "ordinary"))
        }
        let ordinary = LiquidVaporExactRenderer(templates: try .init([.init("plain", "{{ name }}")]))
        await #expect(throws: LiquidVaporExactError.incompatibleTemplateProfile) {
            try await ordinary.renderRich("plain", environment: rich())
        }
        let task = Task {
            withUnsafeCurrentTask { $0?.cancel() }
            return try await renderer.renderRich("root", environment: rich())
        }
        await #expect(throws: CancellationError.self) { try await task.value }
        let limited = LiquidVaporExactRenderer(engine: .init(limits: .init(outputBytes: 4)), templates: bundle)
        await #expect(throws: LiquidError.self) {
            try await limited.renderRich("root", environment: rich())
        }
    }

    @Test func ordinaryExactPublicRoutesRemainTyped() async throws {
        let bundle = try LiquidVaporExactTemplates([.init("greeting.liquid", "Hello {{ name | escape }}")])
        let renderer = LiquidVaporExactRenderer(templates: bundle)
        let direct = try await renderer.renderLiquid("greeting", context: ["name": .string("<Ada>")])
        #expect(direct.data == Data("Hello &lt;Ada&gt;".utf8))
        let witness: any ViewRenderer = renderer.for(Request())
        let encoded = try await witness.render("greeting", Model(name: "<Ada>"))
        #expect(encoded.data == direct.data)
    }

    @Test func richPartialSeesHostInputButNotCallerAssignment() async throws {
        let bundle = try LiquidVaporExactTemplates([
            .init("root", "{% assign scratch = 'caller' %}{% render 'part', explicit: 'passed' %}"),
            .init("part", "{{ article.$descriptor.title }}|{{ scratch }}|{{ explicit }}")
        ], extensionProfile: .closedSystemV1)
        let renderer = LiquidVaporExactRenderer(templates: bundle)
        let view = try await renderer.renderRich("root", environment: rich())
        #expect(view.data == Data("Title||passed".utf8))
    }

    @Test func suspendedFilterCancellationRemainsTerminal() async throws {
        let engine = try LiquidEngine(filters: [.init("await_cancel") { _, _, _ in
            withUnsafeCurrentTask { $0?.cancel() }
            try await Task.sleep(for: .seconds(1))
            return .string("unreachable")
        }])
        let bundle = try LiquidVaporExactTemplates([.init("root", "prefix{{ name | await_cancel }}suffix")])
        let renderer = LiquidVaporExactRenderer(engine: engine, templates: bundle)
        let task = Task { try await renderer.render("root", Model(name: "x")) }
        await #expect(throws: CancellationError.self) { try await task.value }
    }

    @Test func suspendedLiquidFilterCancellationRemainsTerminal() async throws {
        let engine = try LiquidEngine(filters: [.init("await_cancel") { _, _, _ in
            withUnsafeCurrentTask { $0?.cancel() }
            try await Task.sleep(for: .seconds(1))
            return .string("unreachable")
        }])
        let task = Task {
            try await engine.render(template: "prefix{{ name | await_cancel }}suffix", context: ["name": "x"])
        }
        await #expect(throws: CancellationError.self) { try await task.value }
    }

    @Test func actualTCPRoutesAndConcurrentIsolation() async throws {
        let rendezvous = RichHTTPRendezvous()
        let bundle = try LiquidVaporExactTemplates([
            .init("root", "{{ article.$htmlText }}|{% render 'partial' with article as item %}"),
            .init("partial.liquid", "{{ item.$descriptor.title }}"),
            .init("failure", "before{{ article.$plain }}after")
        ], extensionProfile: .closedSystemV1)
        let renderer = LiquidVaporExactRenderer(templates: bundle)
        try await withApp(services: .init(viewRenderer: .provided(renderer))) { app in
            app.get("rich", ":value") { request async throws -> View in
                let value = request.parameters.get("value") ?? "missing"
                let index = value.dropFirst("value".count)
                guard request.headers[.authorization] == "Bearer private-token-\(index)",
                      request.headers[.cookie] == "session=private-cookie-\(index)" else {
                    throw RichHTTPFixtureError.missingHeaders
                }
                try await rendezvous.arrive()
                return try await renderer.renderRich("root", environment: rich(value))
            }
            app.get("failure") { _ async throws -> View in
                try await renderer.renderRich("failure", environment: rich())
            }
            var options = LiveTestOptions()
            options.clientOptions.configuration = .init()
            options.clientOptions.configuration?.connectionPool.concurrentHTTP1ConnectionsPerHostSoftLimit = 32
            try await app.testing(.running, options: options) { client in
                try await withThrowingTaskGroup(of: Void.self) { group in
                    for index in 0..<16 {
                        group.addTask {
                            let response = try await client.get("/rich/value\(index)", headers: [
                                .authorization: "Bearer private-token-\(index)",
                                .cookie: "session=private-cookie-\(index)"
                            ])
                            #expect(response.status.code == 200)
                            #expect(response.headers.contentType == .html)
                            #expect(try await response.body.data() == Data("value\(index)|Title".utf8))
                        }
                    }
                    try await group.waitForAll()
                }
                #expect(await rendezvous.maximumOverlap == 16)
                let response = try await client.get("/failure")
                #expect(response.status.code == 500)
                let body = String(decoding: try await response.body.data() ?? Data(), as: UTF8.self)
                #expect(!body.contains("before"))
                #expect(!body.contains("after"))
            }
        }
    }
}
