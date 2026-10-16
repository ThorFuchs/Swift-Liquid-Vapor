// SPDX-License-Identifier: Apache-2.0
import Foundation
import HTTPTypes
import LiquidVapor
import Logging
import R2HostPolicy
import Testing
import Vapor
import VaporTesting

private final class EventStore: @unchecked Sendable {
    private let lock = NSLock()
    private var events: [PublicErrorEvent] = []
    func append(_ event: PublicErrorEvent) { lock.withLock { events.append(event) } }
    func snapshot() -> [PublicErrorEvent] { lock.withLock { events } }
}
private struct UnknownFailure: Error, CustomStringConvertible {
    let text: String
    var description: String { text }
}
private struct Value<T: Encodable & Sendable>: Encodable, Sendable { let value: T }
private struct BadModel: Encodable, Sendable {
    let text: String
    func encode(to encoder: any Encoder) throws { throw UnknownFailure(text: text) }
}
private struct Principal: Authenticatable { let secret: String }
private struct Envelope: Decodable { let error: Bool; let code: String; let request_id: String }

@Suite("R2 explicit host-owned TCP policy", .serialized)
struct HostPolicyTests {
    @Test(arguments: ["development", "testing", "production"])
    func failuresAndExpectedStatuses(environmentName: String) async throws {
        let environment: Environment = environmentName == "development" ? .development
            : environmentName == "testing" ? .testing : .production
        let store = EventStore()
        // New unpredictable fixture values exercise structural exclusion, not message matching.
        let secrets = (0..<8).map { "sensitive-\($0)-é-e\u{301}-👋-" + UUID().uuidString }
        let hostText = "{\"nested\":{\"private\":\"" + secrets[5] + "\"}}"
        let renderer = try LiquidVaporRenderer(engine: .init(filters: [
            .init("host") { _, _, _ in throw UnknownFailure(text: hostText) },
        ], strictFilters: true), templates: .init([
            .init("value", "PREFIX{{ value }}SUFFIX"),
            .init("host", "PREFIX{{ value | host }}SUFFIX"),
            .init("strict", "PREFIX{{ value | missing_filter }}SUFFIX"),
            .init("partial", "PREFIX{% render 'missing-partial' %}SUFFIX"),
        ]))
        let sourceLimited = try LiquidVaporRenderer(engine: .init(limits: .init(sourceBytes: 9)),
                                                   templates: .init([.init("small", "12345")]))
        let outputLimited = try LiquidVaporRenderer(engine: .init(limits: .init(outputBytes: 4)),
                                                   templates: .init([.init("small", "12345")]))
        let modelLimited = LiquidVaporRenderer(templates: renderer.templates,
                                              encoder: .init(limits: .init(maxUTF8Bytes: 2)))
        let names = ["missing", "host", "strict", "partial", "encoding", "overflow", "nonfinite", "date", "data",
                     "decimal", "wrong-kind", "source-capacity", "output-capacity", "model-capacity", "parse", "unknown",
                     "abort500", "abort401", "abort403", "abort404", "returned500", "returned401", "returned403", "returned404"]
        try await withApp(environment: environment, logger: HostErrorPolicy.logger(),
                          services: .init(viewRenderer: .provided(renderer))) { app in
            app.middleware = HostErrorPolicy.pipeline(reviewed: [app.sessionsMiddleware], metadata: { _, _ in .init(challenge: .bearer) }, export: store.append)
            app.get("auth-required") { request throws -> String in
                #expect(request.auth.get(Principal.self) == nil)
                _ = try request.auth.require(Principal.self)
                Issue.record("Unauthenticated request unexpectedly passed framework auth.require")
                return "unreachable"
            }
            for name in names {
                app.get([.constant(name)]) { req async throws -> Response in
                    req.auth.login(Principal(secret: secrets[3]))
                    req.session.data["private"] = secrets[4]
                    #expect(req.auth.get(Principal.self)?.secret == secrets[3])
                    #expect(req.session.data["private"] == secrets[4])
                    #expect(req.headers[.authorization] == secrets[0])
                    #expect(req.headers[.cookie]?.contains(secrets[1]) == true)
                    #expect(req.headers[.userAgent] == secrets[2])
                    // Exercise the actual ambient logger, including raw Error and metadata.
                    Logger.current.error("\(hostText)", metadata: ["private": "\(secrets[4])"])
                    let view: View
                    switch name {
                    case "encoding": view = try await renderer.render("value", BadModel(text: hostText))
                    case "overflow": view = try await renderer.render("value", Value(value: UInt64.max))
                    case "nonfinite": view = try await renderer.render("value", Value(value: Double.nan))
                    case "date": view = try await renderer.render("value", Value(value: Date()))
                    case "data": view = try await renderer.render("value", Value(value: Data(secrets[5].utf8)))
                    case "decimal": view = try await renderer.render("value", Value(value: Decimal(1)))
                    case "wrong-kind": view = try await renderer.render("value", [secrets[5]])
                    case "source-capacity": view = try await sourceLimited.render("small", Value(value: secrets[5]))
                    case "output-capacity": view = try await outputLimited.render("small", Value(value: secrets[5]))
                    case "model-capacity": view = try await modelLimited.render("value", Value(value: secrets[5]))
                    case "parse":
                        _ = try LiquidVaporTemplates([.init("secret-" + secrets[5], "{% if %}")])
                        Issue.record("Malformed template unexpectedly parsed")
                        throw UnknownFailure(text: hostText)
                    case "unknown": throw UnknownFailure(text: hostText)
                    case "abort500", "abort401", "abort403", "abort404":
                        let status: HTTPResponse.Status = name == "abort401" ? .unauthorized
                            : name == "abort403" ? .forbidden : name == "abort404" ? .notFound : .internalServerError
                        throw Abort(status, headers: [.init("X-Private")!: secrets[6], .wwwAuthenticate: secrets[7]], reason: hostText)
                    case "returned500", "returned401", "returned403", "returned404":
                        let status: HTTPResponse.Status = name == "returned401" ? .unauthorized
                            : name == "returned403" ? .forbidden : name == "returned404" ? .notFound : .internalServerError
                        return Response(status: status, headers: [.init("X-Private")!: secrets[6], .contentType: "application/json"],
                                        body: .init(string: hostText))
                    case "missing": view = try await renderer.render("secret-" + secrets[5], Value(value: secrets[5]))
                    default: view = try await app.viewRenderer.for(req).render(name, Value(value: secrets[5]))
                    }
                    Issue.record("Failure case unexpectedly published a View")
                    return try await view.encodeResponse(for: req)
                }
            }
            try await app.testing(.running) { client in
                var ids = Set<String>()
                for name in names + ["unregistered", "auth-required"] {
                    let response = try await client.get("/\(name)", headers: [
                        .authorization: secrets[0], .cookie: "vapor-session=" + secrets[1],
                        .userAgent: secrets[2], .init("X-Request-ID")!: secrets[7]])
                    let bytes = try #require(try await response.body.data())
                    let body = String(decoding: bytes, as: UTF8.self)
                    let headers = response.headers.map { "\($0.name):\($0.value)" }.joined(separator: "\n")
                    let expected = name.hasSuffix("401") || name == "auth-required" ? 401 : name.hasSuffix("403") ? 403
                        : name.hasSuffix("404") || name == "unregistered" ? 404 : 500
                    #expect(response.status.code == expected)
                    #expect(response.headers.contentType == .json)
                    #expect(response.headers[.cacheControl] == "no-store")
                    #expect(!secrets.contains { body.contains($0) || headers.contains($0) })
                    #expect(!body.contains("PREFIX") && !body.contains("SUFFIX"))
                    #expect(response.headers[.init("X-Private")!] == nil)
                    #expect(response.headers[.wwwAuthenticate] == (expected == 401 ? "Bearer realm=\"example\"" : nil))
                    let envelope = try JSONDecoder().decode(Envelope.self, from: bytes)
                    #expect(envelope.error && UUID(uuidString: envelope.request_id) != nil)
                    #expect(envelope.request_id == response.headers[.init("X-Request-ID")!])
                    #expect(ids.insert(envelope.request_id).inserted)
                    let expectedCode = expected == 401 ? "unauthorized" : expected == 403 ? "forbidden"
                        : expected == 404 ? "not_found" : "internal_error"
                    #expect(envelope.code == expectedCode)
                    print("R2_HTTP " + String(decoding: try JSONEncoder().encode([
                        "environment": environmentName, "release_compilation": String(environment.isRelease),
                        "case": name, "status": String(expected), "body_base64": bytes.base64EncodedString(),
                        "headers": headers, "sentinel_absent": "true",
                    ]), as: UTF8.self))
                }
                let events = store.snapshot()
                #expect(events.count == names.count + 2)
                #expect(Set(events.map { $0.requestID.uuidString }) == ids)
                let exported = String(decoding: try JSONEncoder().encode(events), as: UTF8.self)
                #expect(!secrets.contains { exported.contains($0) })
                print("R2_EVENTS " + exported)
            }
        }
    }

    @Test func publicExampleAndRawHTMLOutput() async throws {
        let events = EventStore()
        try await withPolicyExample(export: events.append) { app in
            let renderer = try LiquidVaporRenderer(templates: .init([.init("raw", "{{ value }}|{{ value | escape }}")]))
            app.get("raw") { _ async throws -> View in
                try await renderer.render("raw", Value(value: "<b>é👋&</b>"))
            }
            try await app.testing(.running) { client in
                let greeting = try await client.get("/hello")
                #expect(greeting.status.code == 200)
                #expect(try await greeting.body.data() == Data("<h1>Hello, &lt;Ada&gt;!</h1>".utf8))
                let raw = try await client.get("/raw")
                #expect(raw.status.code == 200 && raw.headers.contentType == .html)
                #expect(try await raw.body.data() == Data("<b>é👋&</b>|&lt;b&gt;é👋&amp;&lt;/b&gt;".utf8))
            }
        }
        #expect(events.snapshot().isEmpty)
        print("R2_PUBLIC_CONSUMER TCP lifecycle and exact HTML bytes PASS")
    }

    @Test func exactRootAllowlistDoesNotAuthorizeAliases() {
        for (declared, alias) in [("é", "e\u{301}"), ("K", "\u{212A}")] {
            #expect(declared == alias)
            #expect(exactAllowedRoot(declared, allowed: [declared]) != nil)
            #expect(exactAllowedRoot(alias, allowed: [declared]) == nil)
        }
        #expect(exactAllowedRoot("home.liquid", allowed: ["home"]) == nil)
        #expect(exactAllowedRoot("../home", allowed: ["home"]) == nil)
        #expect(exactAllowedRoot("k", allowed: ["K"]) == nil)
    }
}
