// SPDX-License-Identifier: Apache-2.0
import Liquid
import Testing

@testable import LiquidVapor

private actor CoreBarrier {
    var waiters: [CheckedContinuation<Void, Never>] = []
    func arrive() async {
        await withCheckedContinuation { continuation in
            waiters.append(continuation)
            if waiters.count == 16 {
                let ready = waiters
                waiters.removeAll()
                for waiter in ready { waiter.resume() }
            }
        }
    }
}

@Suite("Real Liquid and adapter core composition; no Vapor witness claim")
struct CoreCompositionTests {
    struct Model: Encodable, Sendable { let value: String }
    enum HostFailure: Error, Equatable { case sentinel }

    @Test func completePartialsAndNativeScopes() async throws {
        let bundle = try LiquidVaporTemplates([
            .init(
                "root",
                "{% assign local = 'parent' %}{% assign scratch = 'caller' %}{% include 'parts/card' %}|{% render 'parts/card', local: 'child' %}"),
            .init("parts/card.liquid", "{{ local }}:{{ value }}:{{ scratch }}"),
        ])
        let context = try LiquidVaporContextEncoder().encode(Model(value: "V"))
        let output = try await LiquidEngine().render(
            try bundle.template(named: "root"), context: context, templates: bundle.compiled)
        #expect(output == "parent:V:caller|child:V:")
    }

    @Test func rawEscapedCollectionsAndFilters() async throws {
        let engine = try LiquidEngine(filters: [.init("markup") { _, _, _ in .string("<b>&</b>") }])
        let bundle = try LiquidVaporTemplates([
            .init(
                "root",
                "{{ value }}|{{ value | escape }}|{{ items }}|{{ obj.child }}|{{ value | markup }}|{{ value | markup | escape }}"
            )
        ])
        let output = try await engine.render(
            try bundle.template(named: "root"),
            context: ["value": "<&\"'>", "items": ["<a>", "&b"], "obj": ["child": "<c>"]], templates: bundle.compiled)
        #expect(output.contains("<&\"'>|&lt;&amp;&quot;&#39;&gt;"))
        #expect(output.contains("<a>&b|<c>|<b>&</b>|&lt;b&gt;&amp;&lt;/b&gt;"))
    }

    @Test func nativeQuotasAndMissingPartials() async throws {
        let cases: [(String, LiquidLimits, String)] = [
            ("12345", .init(outputBytes: 4), "outputBytes"),
            ("{% for i in items %}x{% endfor %}", .init(loopIterations: 2), "loopIterations"),
            ("{% render 'root' %}", .init(nestingDepth: 4), "nestingDepth"),
            ("12345", .init(sourceBytes: 9), "sourceBytes"),
            ("{{ value }}", .init(contextValues: 1), "contextValues"),
            ("{% for i in (1..3) %}{{ i }}{% endfor %}", .init(renderSteps: 1), "renderSteps"),
        ]
        for (text, limits, quota) in cases {
            let bundle = try LiquidVaporTemplates([.init("root", text)])
            do {
                _ = try await LiquidEngine(limits: limits).render(
                    try bundle.template(named: "root"), context: ["value": "x", "extra": "y", "items": [1, 2, 3]],
                    templates: bundle.compiled)
                Issue.record("Expected \(quota) failure")
            } catch LiquidError.limitExceeded(let name) { #expect(name == quota) }
        }
        let missing = try LiquidVaporTemplates([.init("root", "{% include 'not-supplied' %}")])
        await #expect(throws: (any Error).self) {
            try await LiquidEngine().render(try missing.template(named: "root"), templates: missing.compiled)
        }
    }

    @Test func hostFailureAndStrictFilters() async throws {
        let bundle = try LiquidVaporTemplates([.init("root", "before{{ value | fail }}after")])
        let engine = try LiquidEngine(filters: [.init("fail") { _, _, _ in throw HostFailure.sentinel }])
        await #expect(throws: HostFailure.sentinel) {
            try await engine.render(try bundle.template(named: "root"), templates: bundle.compiled)
        }
        await #expect(throws: (any Error).self) {
            try await LiquidEngine(strictFilters: true).render(
                try bundle.template(named: "root"), templates: bundle.compiled)
        }
    }

    @Test func simultaneousContextsAndErrorState() async throws {
        let barrier = CoreBarrier()
        let engine = try LiquidEngine(filters: [
            .init("rendezvous") { value, _, _ in
                await barrier.arrive()
                if value == "fail" { throw HostFailure.sentinel }
                return value
            }
        ])
        let bundle = try LiquidVaporTemplates([.init("root", "{{ value | rendezvous }}")])
        let results = try await withThrowingTaskGroup(of: String.self, returning: Set<String>.self) { group in
            for i in 0..<16 {
                group.addTask {
                    do {
                        let context = try LiquidVaporContextEncoder().encode(Model(value: i == 0 ? "fail" : "user\(i)"))
                        return try await engine.render(
                            try bundle.template(named: "root"), context: context, templates: bundle.compiled)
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
