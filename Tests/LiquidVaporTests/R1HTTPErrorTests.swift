// SPDX-License-Identifier: Apache-2.0
import Foundation
import Liquid
import LiquidVapor
import Logging
import Testing
import Vapor
import VaporTesting

private final class R1LogStore: @unchecked Sendable {
    private let lock = NSLock()
    private var entries: [String] = []
    func append(_ text: String) { lock.withLock { entries.append(text) } }
    func text() -> String { lock.withLock { entries.joined(separator: "\n") } }
}

private struct R1LogHandler: LogHandler {
    let store: R1LogStore
    var metadata: Logger.Metadata = [:]
    var logLevel: Logger.Level = .trace
    subscript(metadataKey key: String) -> Logger.Metadata.Value? {
        get { metadata[key] }
        set { metadata[key] = newValue }
    }
    func log(event: LogEvent) {
        store.append("\(event.message) \(self.metadata) \(event.metadata ?? [:]) \(String(describing: event.error))")
    }
}

private struct R1SecretError: Error, CustomStringConvertible {
    var description: String { "R1-sensitive-host-value" }
}

@Suite("R1 actual HTTP error disclosure and application-policy proposal", .serialized)
struct R1HTTPErrorTests {
    struct Principal: Authenticatable { let secret: String }
    struct Model<T: Encodable & Sendable>: Encodable, Sendable { let value: T }
    struct ThrowingModel: Encodable, Sendable {
        func encode(to encoder: any Encoder) throws { throw R1SecretError() }
    }
    struct Envelope: Decodable { let error: Bool; let reason: String }
    static let secrets = ["R1-sensitive-authorization", "R1-sensitive-cookie", "R1-sensitive-header",
                          "R1-sensitive-auth", "R1-sensitive-session", "R1-sensitive-model", "R1-sensitive-host-value"]

    @Test(arguments: ["development", "testing", "production", "proposed-production"])
    func realTCPErrorResponses(mode: String) async throws {
        let proposed = mode == "proposed-production"
        let environment: Environment = mode == "development" ? .development : mode == "testing" ? .testing : .production
        let store = R1LogStore()
        // Vapor 4's HTTP server logs decoded request heads, headers included, at trace level.
        // The proposed production policy therefore also runs its logger at debug or above.
        let logger = Logger(label: "r1-errors") { _ in R1LogHandler(store: store, logLevel: proposed ? .debug : .trace) }
        let templates = try LiquidVaporTemplates([
            .init("value", "prefix{{ value }}suffix"),
            .init("strict", "prefix{{ value | absent_filter }}suffix"),
            .init("partial", "prefix{% render 'absent' %}suffix"),
            .init("host", "prefix{{ value | host_failure }}suffix"),
            .init("cancel", "prefix{{ value | await_cancel }}suffix"),
        ])
        let engine = try LiquidEngine(filters: [
            .init("host_failure") { _, _, _ in throw R1SecretError() },
            .init("await_cancel") { _, _, _ in
                // Cancellation occurs while a real host filter suspends, not by disconnect timing.
                withUnsafeCurrentTask { $0?.cancel() }
                try await Task.sleep(for: .seconds(1))
                return .string("unreachable")
            },
        ], strictFilters: true)
        let renderer = LiquidVaporRenderer(engine: engine, templates: templates)
        let sourceLimited = LiquidVaporRenderer(engine: .init(limits: .init(sourceBytes: 9)),
                                               templates: try .init([.init("small", "12345")]))
        let outputLimited = LiquidVaporRenderer(engine: .init(limits: .init(outputBytes: 4)),
                                               templates: try .init([.init("small", "12345")]))
        try await withApp(environment: environment, logger: logger, renderer: renderer) { app in
            if proposed {
                // Maintainer-review fixture only: replace the default error/logging middleware.
                // The shipping library and public example do not install this policy.
                app.middleware = .init()
                app.middleware.use(ErrorMiddleware { _, _ in
                    Response(status: .internalServerError, headers: ["Content-Type": "application/json; charset=utf-8"],
                             body: .init(string: "{\"error\":true,\"reason\":\"Internal Server Error\"}"))
                })
            }
            app.middleware.use(app.sessions.middleware)
            let names = ["missing", "strict", "partial", "host", "cancel", "encoding", "overflow", "nonfinite",
                         "date", "data", "decimal", "wrong-kind", "source-capacity", "output-capacity", "abort"]
            for name in names {
                app.get([.constant(name)]) { req async throws -> View in
                    req.auth.login(Principal(secret: Self.secrets[3]))
                    req.session.data["secret"] = Self.secrets[4]
                    guard req.auth.get(Principal.self)?.secret == Self.secrets[3],
                          req.session.data["secret"] == Self.secrets[4],
                          req.headers.first(name: .authorization) == Self.secrets[0],
                          req.headers.first(name: .cookie)?.contains(Self.secrets[1]) == true,
                          req.headers.first(name: .userAgent) == Self.secrets[2] else { throw R1SecretError() }
                    switch name {
                    case "encoding": return try await renderer.render("value", ThrowingModel())
                    case "overflow": return try await renderer.render("value", Model(value: UInt64.max))
                    case "nonfinite": return try await renderer.render("value", Model(value: Double.infinity))
                    case "date": return try await renderer.render("value", Model(value: Date(timeIntervalSince1970: 0)))
                    case "data": return try await renderer.render("value", Model(value: Data(Self.secrets[5].utf8)))
                    case "decimal": return try await renderer.render("value", Model(value: Decimal(1)))
                    case "wrong-kind": return try await renderer.render("value", [Self.secrets[5]])
                    case "source-capacity": return try await sourceLimited.render("small", Model(value: Self.secrets[5]))
                    case "output-capacity": return try await outputLimited.render("small", Model(value: Self.secrets[5]))
                    case "abort": throw Abort(.internalServerError, headers: ["X-Host-Detail": Self.secrets[6]], reason: Self.secrets[6])
                    case "cancel": return try await Task { try await renderer.render(name, Model(value: Self.secrets[5])) }.value
                    default: return try await req.view.render(name, Model(value: Self.secrets[5]))
                    }
                }
            }
            try await app.testing(.running) { client in
                for name in names {
                    let response = try await client.get("/\(name)", headers: [
                        .authorization: Self.secrets[0], .cookie: "vapor-session=" + Self.secrets[1], .userAgent: Self.secrets[2]])
                    #expect(response.status.code == 500)
                    #expect(response.headers.contentType == .json)
                    let bytes = try #require(try await response.body.data())
                    let body = String(decoding: bytes, as: UTF8.self)
                    let headers = response.headers.map { "\($0.name): \($0.value)" }.joined(separator: "\n")
                    let envelope = try JSONDecoder().decode(Envelope.self, from: bytes)
                    #expect(envelope.error)
                    #expect(!body.contains("prefix") && !body.contains("suffix"))
                    let bodyLeak = Self.secrets.contains { body.contains($0) }
                    let headerLeak = Self.secrets.contains { headers.contains($0) }
                    let expectedBodyLeak = !proposed && (name == "abort" || (!environment.isRelease && ["host", "encoding"].contains(name)))
                    #expect(bodyLeak == expectedBodyLeak)
                    #expect(headerLeak == (!proposed && name == "abort"))
                    if proposed {
                        #expect(bytes == Data("{\"error\":true,\"reason\":\"Internal Server Error\"}".utf8))
                        #expect(envelope.reason == "Internal Server Error")
                    } else if environment.isRelease && name != "abort" {
                        #expect(envelope.reason == "Something went wrong.")
                    }
                    var safeBody = body
                    for secret in Self.secrets { safeBody = safeBody.replacingOccurrences(of: secret, with: "[REDACTED]") }
                    let record: [String: String] = ["mode": mode, "release_configuration": String(environment.isRelease), "case": name, "status": "500",
                        "content_type": response.headers.first(name: .contentType) ?? "", "redacted_body": safeBody,
                        "body_leak": String(bodyLeak), "header_leak": String(headerLeak),
                        "header_names": response.headers.map { String(describing: $0.name) }.sorted().joined(separator: ",")]
                    print("R1_HTTP " + String(decoding: try JSONEncoder().encode(record), as: UTF8.self))
                }
            }
        }
        let captured = store.text()
        let logLeak = Self.secrets.contains { captured.contains($0) }
        #expect(logLeak == !proposed)
        print("R1_LOG " + mode + " contains_sensitive_fixture=" + String(logLeak))
    }
}
