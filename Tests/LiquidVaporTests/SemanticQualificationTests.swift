// SPDX-License-Identifier: Apache-2.0
import Foundation
import Liquid
import Testing
import Vapor

@testable import LiquidVapor

private actor StartBarrier {
    let count: Int
    var waiters: [CheckedContinuation<Void, Never>] = []
    init(_ count: Int) { self.count = count }
    func arrive() async {
        await withCheckedContinuation { continuation in
            waiters.append(continuation)
            if waiters.count == count {
                let ready = waiters
                waiters.removeAll()
                for waiter in ready { waiter.resume() }
            }
        }
    }
}

@Suite("Pinned Liquid semantic and operational qualification")
struct SemanticQualificationTests {
    enum HostFailure: Error, Equatable { case sentinel }
    struct Model: Encodable, Sendable { let value: String }

    @Test func includesRenderScopeAndNestedSuffix() async throws {
        let bundle = try LiquidVaporTemplates([
            .init(
                "root",
                "{% assign local = 'parent' %}{% assign scratch = 'caller' %}{% include 'parts/card' %}|{% render 'parts/card', local: 'child' %}"),
            .init("parts/card.liquid", "{{ local }}:{{ value }}:{{ scratch }}"),
        ])
        let renderer = LiquidVaporRenderer(templates: bundle)
        let context: LiquidObject = ["value": "V"]
        let expected = try await renderer.engine.render(
            try bundle.template(named: "root"), context: context, templates: bundle.compiled)
        let view = try await renderer.renderLiquid("root", context: context)
        #expect(String(decoding: view.bytes, as: UTF8.self) == expected)
        // Original host inputs remain visible; caller-local assignments do not.
        #expect(expected == "parent:V:caller|child:V:")
    }

    @Test func collectionsAndCustomFiltersMatchEngineHTML() async throws {
        let engine = try LiquidEngine(filters: [.init("markup") { _, _, _ in .string("<i>&\"'</i>") }])
        let bundle = try LiquidVaporTemplates([
            .init(
                "html",
                "{{ value }}|{{ value | escape }}|{{ items }}|{{ object }}|{{ object.child }}|{{ value | markup }}|{{ value | markup | escape }}"
            )
        ])
        let context: LiquidObject = ["value": "<&\"'>", "items": ["<a>", "&b"], "object": ["child": "<c>"]]
        let expected = try await engine.render(
            try bundle.template(named: "html"), context: context, templates: bundle.compiled)
        let view = try await LiquidVaporRenderer(engine: engine, templates: bundle).renderLiquid(
            "html", context: context)
        #expect(String(decoding: view.bytes, as: UTF8.self) == expected)
        #expect(expected.contains("<i>&\"'</i>"))
        #expect(expected.contains("&lt;"))
    }

    @Test func syntaxAndMissingPartialFailures() async throws {
        #expect(throws: (any Error).self) {
            try LiquidVaporTemplates([.init("bad", "{% if true %}")], syntaxMode: .strict)
        }
        let bundle = try LiquidVaporTemplates([.init("root", "{% render 'absent' %}")])
        await #expect(throws: (any Error).self) {
            try await LiquidVaporRenderer(templates: bundle).render("root", Model(value: "x"))
        }
    }

    @Test func filterFailureAndHostExceptionRemainTerminal() async throws {
        let bundle = try LiquidVaporTemplates([.init("root", "prefix{{ value | fail }}suffix")])
        for recoverable in [true, false] {
            let engine = try LiquidEngine(filters: [
                .init("fail") { _, _, _ in
                    if recoverable { throw LiquidFilterFailure("sentinel") }
                    throw HostFailure.sentinel
                }
            ])
            let renderer = LiquidVaporRenderer(engine: engine, templates: bundle)
            if recoverable {
                await #expect(throws: (any Error).self) { try await renderer.render("root", Model(value: "x")) }
            } else {
                await #expect(throws: HostFailure.sentinel) { try await renderer.render("root", Model(value: "x")) }
            }
        }
    }

    @Test func nativeLimitsRemainDistinctFromConversion() async throws {
        let sources: [(String, LiquidLimits, String)] = [
            ("12345", .init(outputBytes: 4), "outputBytes"),
            ("{% for i in items %}x{% endfor %}", .init(loopIterations: 2), "loopIterations"),
            ("{% render 'root' %}", .init(nestingDepth: 4), "nestingDepth"),
            ("12345", .init(sourceBytes: 9), "sourceBytes"),
            ("{{ value }}", .init(contextValues: 1), "contextValues"),
            ("{% for i in (1..3) %}{{ i }}{% endfor %}", .init(renderSteps: 1), "renderSteps"),
        ]
        for (source, limits, quota) in sources {
            let bundle = try LiquidVaporTemplates([.init("root", source)])
            let renderer = LiquidVaporRenderer(engine: .init(limits: limits), templates: bundle)
            do {
                _ = try await renderer.renderLiquid("root", context: ["value": "x", "extra": "y", "items": [1, 2, 3]])
                Issue.record("Expected \(quota) failure")
            } catch LiquidError.limitExceeded(let name) { #expect(name == quota) }
        }
    }

    @Test func cancellationInsideFilterPublishesNoView() async throws {
        let engine = try LiquidEngine(filters: [
            .init("cancel") { _, _, _ in
                withUnsafeCurrentTask { $0?.cancel() }
                return .string("late")
            }
        ])
        let bundle = try LiquidVaporTemplates([.init("root", "{{ value | cancel }}")])
        let renderer = LiquidVaporRenderer(engine: engine, templates: bundle)
        let task = Task { try await renderer.render("root", Model(value: "x")) }
        await #expect(throws: CancellationError.self) { try await task.value }
    }

    @Test func sixteenSimultaneousRendersAndFailuresAreIsolated() async throws {
        let barrier = StartBarrier(16)
        let engine = try LiquidEngine(filters: [
            .init("rendezvous") { value, _, _ in
                await barrier.arrive()
                if value == .string("fail") { throw HostFailure.sentinel }
                return value
            }
        ])
        let bundle = try LiquidVaporTemplates([.init("root", "{{ value | rendezvous }}")])
        let renderer = LiquidVaporRenderer(engine: engine, templates: bundle)
        let results = try await withThrowingTaskGroup(of: String.self, returning: Set<String>.self) { group in
            for i in 0..<16 {
                group.addTask {
                    do {
                        let view = try await renderer.render("root", Model(value: i == 0 ? "fail" : "user\(i)"))
                        return String(decoding: view.bytes, as: UTF8.self)
                    } catch HostFailure.sentinel { return "expected-failure" }
                }
            }
            var results = Set<String>()
            for try await value in group { results.insert(value) }
            return results
        }
        #expect(results == Set(["expected-failure"] + (1..<16).map { "user\($0)" }))
    }
}
