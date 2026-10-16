// SPDX-License-Identifier: Apache-2.0
import Foundation
import Liquid
import LiquidVapor
import Testing
import Vapor
import VaporTesting

private enum HTTPFixtureFailure: Error { case host, barrierTimeout, missingRequestSecret }

private actor HTTPRendezvous {
    let required: Int
    private(set) var arrivals = 0
    private var departures = 0
    private(set) var maximumOverlap = 0
    init(_ required: Int) { self.required = required }
    func arrive() async throws {
        arrivals += 1
        maximumOverlap = max(maximumOverlap, arrivals - departures)
        let deadline = ContinuousClock.now.advanced(by: .seconds(10))
        while arrivals < required {
            if ContinuousClock.now >= deadline { throw HTTPFixtureFailure.barrierTimeout }
            try await Task.sleep(for: .milliseconds(5))
        }
        departures += 1
    }
}

@Suite("Vapor 5 app initialization and HTTP integration")
struct VaporIntegrationTests {
    struct User: Encodable, Sendable { let name: String }
    struct Principal: Authenticatable { let secret: String }
    struct Value<T: Encodable & Sendable>: Encodable, Sendable { let value: T }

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
                let data = try await response.body.data()
                #expect(data == Data("<p>Hello &lt;Ada&gt;!</p>".utf8))
            }
        }
    }

    @Test(arguments: [false, true]) func concurrentRoutesAndRequestSecrets(live: Bool) async throws {
        let rendezvous = HTTPRendezvous(17)
        let probes = ["request", "headers", "cookie", "cookies", "authorization", "auth.secret", "session.secret",
                      "request.headers.authorization", "request.cookies", "request.auth.secret", "request.session.secret", "secret"]
        let templates = try LiquidVaporTemplates([
            .init("isolated", "{{ name | rendezvous }}" + probes.map { "|{{ \($0) }}" }.joined())
        ])
        let engine = try LiquidEngine(filters: [.init("rendezvous") { value, _, _ in
            try await rendezvous.arrive()
            if value == .string("host-error") { throw HTTPFixtureFailure.host }
            return value
        }])
        let services = Application.ServiceConfiguration(
            viewRenderer: .provided(LiquidVaporRenderer(engine: engine, templates: templates)))
        try await withApp(services: services) { app in
            app.middleware.use(app.sessionsMiddleware)
            app.get("isolated", ":name") { req async throws -> View in
                let name = req.parameters.get("name") ?? "missing"
                req.auth.login(Principal(secret: "auth-private-\(name)"))
                req.session.data["secret"] = "session-private-\(name)"
                guard req.auth.get(Principal.self)?.secret == "auth-private-\(name)",
                      req.session.data["secret"] == "session-private-\(name)",
                      req.headers[.authorization] == "Bearer authorization-private-\(name)",
                      req.headers[.userAgent] == "header-private-\(name)",
                      req.headers[.cookie]?.contains("cookie-private-\(name)") == true else {
                    throw HTTPFixtureFailure.missingRequestSecret
                }
                return try await app.viewRenderer.for(req).render("isolated", User(name: name))
            }
            var options = LiveTestOptions()
            options.clientOptions.configuration = .init()
            // All 17 requests must reach the server-side filter before any can finish.
            options.clientOptions.configuration?.connectionPool.concurrentHTTP1ConnectionsPerHostSoftLimit = 32
            try await app.testing(live ? .running : .inMemory, options: options) { client in
                let values = try await withThrowingTaskGroup(of: String.self, returning: Set<String>.self) { group in
                    for i in 0..<17 {
                        group.addTask {
                            let name = i == 16 ? "host-error" : "user\(i)"
                            let response = try await client.get(
                                "/isolated/\(name)", headers: [
                                    .authorization: "Bearer authorization-private-\(name)",
                                    .cookie: "vapor-session=cookie-private-\(name)",
                                    .userAgent: "header-private-\(name)"])
                            let bytes = try await response.body.data()
                            let body = String(decoding: bytes ?? Data(), as: UTF8.self)
                            #expect(!body.contains("private-"))
                            if i == 16 {
                                #expect(response.status.code == 500)
                                return "expected-host-failure"
                            }
                            #expect(response.status.code == 200)
                            #expect(response.headers.contentType == .html)
                            #expect(bytes == Data((name + String(repeating: "|", count: probes.count)).utf8))
                            return body
                        }
                    }
                    var values = Set<String>()
                    for try await value in group { values.insert(value) }
                    return values
                }
                let expected = (0..<16).map { "user\($0)" + String(repeating: "|", count: probes.count) }
                #expect(values == Set(expected + ["expected-host-failure"]))
                #expect(await rendezvous.arrivals == 17)
                #expect(await rendezvous.maximumOverlap == 17)
            }
        }
    }

    @Test func rawEscapedUnicodeAndSuffixBytesOverHTTP() async throws {
        let templates = try LiquidVaporTemplates([.init("unicode.liquid", "{{ value }}|{{ value | escape }}")])
        let renderer = LiquidVaporRenderer(templates: templates)
        try await withApp(services: .init(viewRenderer: .provided(renderer))) { app in
            app.get("unicode") { req async throws -> View in
                try await app.viewRenderer.for(req).render("unicode", Value(value: "<b>é e\u{301}👋&</b>"))
            }
            try await app.testing(.running) { client in
                let response = try await client.get("/unicode")
                #expect(response.status.code == 200)
                #expect(response.headers.contentType == .html)
                let data = try await response.body.data()
                let expected = "<b>é e\u{301}👋&</b>|&lt;b&gt;é e\u{301}👋&amp;&lt;/b&gt;"
                #expect(data == Data(expected.utf8))
            }
        }
    }

    @Test func failedOperationsNeverBecomeSuccessfulHTTPViews() async throws {
        let templates = try LiquidVaporTemplates([
            .init("value", "prefix{{ value }}suffix"),
            .init("strict", "prefix{{ value | nonexistent_filter }}suffix"),
            .init("partial", "prefix{% render 'absent' %}suffix"),
            .init("host", "prefix{{ value | host_failure }}suffix"),
            .init("cancel", "prefix{{ value | cancel }}suffix"),
        ])
        let engine = try LiquidEngine(filters: [
            .init("host_failure") { _, _, _ in throw HTTPFixtureFailure.host },
            .init("cancel") { _, _, _ in
                withUnsafeCurrentTask { $0?.cancel() }
                return .string("late")
            },
        ], strictFilters: true)
        let renderer = LiquidVaporRenderer(engine: engine, templates: templates)
        // Bundle admission succeeds; the native engine independently rejects root+registry source work.
        let sourceLimited = LiquidVaporRenderer(
            engine: .init(limits: .init(sourceBytes: 9)), templates: try .init([.init("small", "12345")]))
        let outputLimited = LiquidVaporRenderer(
            engine: .init(limits: .init(outputBytes: 4)), templates: try .init([.init("small", "12345")]))
        try await withApp(services: .init(viewRenderer: .provided(renderer))) { app in
            for name in ["missing", "strict", "partial", "host", "cancel"] {
                app.get([.constant(name)]) { req async throws -> View in
                    if name == "cancel" {
                        // Cancel the render operation without cancelling the in-memory test's caller task.
                        return try await Task {
                            try await app.viewRenderer.for(req).render(name, Value(value: "untrusted"))
                        }.value
                    }
                    return try await app.viewRenderer.for(req).render(name, Value(value: "untrusted"))
                }
            }
            app.get("overflow") { req async throws -> View in
                try await app.viewRenderer.for(req).render("value", Value(value: UInt64.max))
            }
            app.get("nonfinite") { req async throws -> View in
                try await app.viewRenderer.for(req).render("value", Value(value: Double.infinity))
            }
            app.get("date") { req async throws -> View in
                try await app.viewRenderer.for(req).render("value", Value(value: Date(timeIntervalSince1970: 0)))
            }
            app.get("data") { req async throws -> View in
                try await app.viewRenderer.for(req).render("value", Value(value: Data([1, 2, 3])))
            }
            app.get("decimal") { req async throws -> View in
                try await app.viewRenderer.for(req).render("value", Value(value: Decimal(1)))
            }
            app.get("wrong-kind") { req async throws -> View in
                try await app.viewRenderer.for(req).render("value", ["array-root"])
            }
            app.get("source-capacity") { _ async throws -> View in
                try await sourceLimited.render("small", User(name: "x"))
            }
            app.get("output-capacity") { _ async throws -> View in
                try await outputLimited.render("small", User(name: "x"))
            }
            try await app.testing { client in
                for name in ["missing", "strict", "partial", "host", "cancel", "overflow", "nonfinite",
                             "date", "data", "decimal", "wrong-kind", "source-capacity", "output-capacity"] {
                    let response = try await client.get("/\(name)")
                    #expect(response.status.code == 500, "\(name) must not return a successful partial view")
                    _ = try await response.body.data()
                }
            }
        }
    }
}
