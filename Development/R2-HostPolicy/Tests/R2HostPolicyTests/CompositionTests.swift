// SPDX-License-Identifier: Apache-2.0
import Foundation
import HTTPTypes
import LiquidVapor
import Logging
import R2HostPolicy
import Testing
import Vapor
import VaporTesting

private final class Record: @unchecked Sendable {
    private let lock = NSLock()
    private var calls = 0
    private var events: [PublicErrorEvent] = []
    private var logs: [[String: String]] = []
    func visit() { lock.withLock { calls += 1 } }
    func event(_ value: PublicErrorEvent) { lock.withLock { events.append(value) } }
    func log(_ value: [String: String]) { lock.withLock { logs.append(value) } }
    var snapshot: (Int, [PublicErrorEvent], [[String: String]]) { lock.withLock { (calls, events, logs) } }
}
private struct ClosedSink: LogHandler {
    let record: Record
    var metadata: Logger.Metadata = [:]
    var logLevel: Logger.Level = .trace
    subscript(metadataKey key: String) -> Logger.Metadata.Value? {
        get { metadata[key] }
        set { metadata[key] = newValue }
    }
    func log(event: LogEvent) {
        var value = (event.metadata ?? [:]).mapValues { String(describing: $0) }
        value["message"] = String(describing: event.message)
        record.log(value)
    }
}
private struct ExistingHostLayer: Middleware {
    let record: Record
    let secret: String
    func respond(to request: Request, chainingTo next: any Responder) async throws -> Response {
        record.visit()
        #expect(request.session.data["private"] == nil) // Sessions layer really precedes this one.
        request.session.data["private"] = secret
        if request.url.path == "/denied" {
            HostErrorPolicy.auditDenied(authentication: true)
            _ = try request.auth.require(User.self)
        }
        if request.url.path == "/audit" {
            HostErrorPolicy.auditDenied(authentication: false)
            throw Abort(.forbidden, reason: secret)
        }
        if request.headers[.authorization] == "Bearer approved-fixture" { request.auth.login(User()) }
        var response = try await next.respond(to: request)
        response.headers[.init("X-Host-Reviewed")!] = "active"
        if response.status.code >= 300 { response.headers[.init("X-Private-Middleware")!] = secret }
        return response
    }
    struct User: Authenticatable {}
}

@Suite("R3 explicit middleware composition over native TCP", .serialized)
struct CompositionTests {
    @Test(arguments: ["development", "testing", "production"])
    func compositionAndProtocolPolicy(environmentName: String) async throws {
        let environment: Environment = environmentName == "development" ? .development
            : environmentName == "testing" ? .testing : .production
        let record = Record()
        let secret = "sensitive-r3-é-👋-" + UUID().uuidString
        let exporter = HostErrorPolicy.loggingExporter(to: Logger(label: "closed-host-audit") { _ in ClosedSink(record: record) })
        let statuses = [400, 401, 403, 404, 405, 413, 415, 429, 500, 503, 418, 302]
        let renderer = try LiquidVaporRenderer(templates: .init([.init("ok", "OK")]))
        try await withApp(environment: environment, logger: HostErrorPolicy.logger(),
                          services: .init(viewRenderer: .provided(renderer))) { app in
            // The complete stack is explicit; nothing is taken from an unknown existing app.
            let existing: [any Middleware] = [
                CORSMiddleware(configuration: .init(allowedOrigin: .custom("https://example.test"),
                    allowedMethods: [.get, .head, .options], allowedHeaders: [.authorization])),
                app.sessionsMiddleware,
                ExistingHostLayer(record: record, secret: secret),
                // Deliberately exercise an inner serializer. Ambient raw reporting is discarded;
                // the outer boundary reconstructs its response and emits exactly one failure.
                ErrorMiddleware.default(environment: environment),
            ]
            app.middleware = HostErrorPolicy.pipeline(reviewed: existing, metadata: { request, _ in
                .init(challenge: request.url.path.contains("basic") ? .basic : .bearer,
                      allow: request.url.path.contains("noallow") ? [] : [.GET, .HEAD],
                      retrySeconds: 17, rateLimit: .init(limit: 20, remaining: 0),
                      exampleCORS: request.headers[.origin] == "https://example.test", reviewedMarker: true)
            }, export: { event in record.event(event); exporter(event) })
            app.get("ok") { request throws -> String in
                _ = try request.auth.require(ExistingHostLayer.User.self)
                #expect(request.session.data["private"] == secret)
                return "OK"
            }
            app.get("denied") { _ in Issue.record("Authentication was bypassed"); return "unreachable" }
            app.get("audit") { _ in Issue.record("Audit denial was bypassed"); return "unreachable" }
            app.get("noallow") { _ in Response(status: .methodNotAllowed, headers: [.allow: secret], body: .init(string: secret)) }
            for status in statuses {
                for kind in ["returned", "thrown"] {
                    for scheme in (status == 401 ? ["basic", "bearer"] : ["bearer"]) {
                        let path = "\(kind)-\(status)-\(scheme)"
                        app.get([.constant(path)]) { _ throws -> Response in
                            Logger.current.error("\(secret)", metadata: ["credential": "\(secret)"])
                            let headers: HTTPFields = [.wwwAuthenticate: secret, .allow: secret, .retryAfter: secret,
                                .location: secret, .init("RateLimit-Limit")!: secret, .init("X-Private")!: secret]
                            if kind == "thrown" { throw Abort(.init(code: status), headers: headers, reason: secret) }
                            return Response(status: .init(code: status), headers: headers, body: .init(string: secret))
                        }
                    }
                }
            }
            try await app.testing(.running) { client in
                let ok = try await client.get("/ok", headers: [.authorization: "Bearer approved-fixture"])
                #expect(ok.status.code == 200 && ok.headers[.init("X-Host-Reviewed")!] == "active")
                #expect(try await ok.body.data() == Data("OK".utf8))
                #expect(ok.headers[.init("X-Private-Middleware")!] == nil)
                var captures = 0
                for path in statuses.flatMap({ status in
                    ["returned", "thrown"].flatMap { kind in
                        (status == 401 ? ["basic", "bearer"] : ["bearer"]).map { "\(kind)-\(status)-\($0)" }
                    }
                }) + ["denied", "audit", "noallow", "ok"] {
                    let response = try await client.get("/\(path)", headers: [.origin: "https://example.test",
                        .authorization: secret, .cookie: "vapor-session=" + secret, .init("X-Request-ID")!: secret])
                    let bytes = try #require(try await response.body.data())
                    let headers = response.headers.map { "\($0.name):\($0.value)" }.joined(separator: "\n")
                    let code = Int(path.split(separator: "-").dropFirst().first ?? "") ?? (path == "audit" ? 403 : path == "noallow" ? 405 : 401)
                    let expected = [418, 302].contains(code) || path == "noallow" ? 500 : code
                    #expect(response.status.code == expected)
                    #expect(!String(decoding: bytes, as: UTF8.self).contains(secret) && !headers.contains(secret))
                    #expect(response.headers[.init("X-Private-Middleware")!] == nil && response.headers[.location] == nil)
                    #expect(response.headers[.init("X-Host-Reviewed")!] == "active")
                    #expect(response.headers[.accessControlAllowOrigin] == "https://example.test")
                    #expect(response.headers[.wwwAuthenticate] == (expected == 401 ? (path.contains("basic") ? "Basic realm=\"example\"" : "Bearer realm=\"example\"") : nil))
                    #expect(response.headers[.allow] == (expected == 405 ? "GET, HEAD" : nil))
                    #expect(response.headers[.retryAfter] == ([429, 503].contains(expected) ? "17" : nil))
                    #expect(response.headers[.init("RateLimit-Limit")!] == (expected == 429 ? "20" : nil))
                    #expect(response.headers[.init("RateLimit-Remaining")!] == (expected == 429 ? "0" : nil))
                    let object = try #require(JSONSerialization.jsonObject(with: bytes) as? [String: Any])
                    #expect(Set(object.keys) == ["error", "code", "request_id"])
                    #expect(object["error"] as? Bool == true)
                    let id = try #require(object["request_id"] as? String)
                    #expect(UUID(uuidString: id) != nil && response.headers[.init("X-Request-ID")!] == id)
                    print("R3_HTTP " + String(decoding: try JSONEncoder().encode([
                        "environment": environmentName, "release_compilation": String(environment.isRelease),
                        "case": path, "status": String(expected), "body_base64": bytes.base64EncodedString(),
                        "headers": headers, "sentinel_absent": "true",
                    ]), as: UTF8.self))
                    captures += 1
                }
                let preflight = try await client.send(.options, headers: [.origin: "https://example.test",
                    .accessControlRequestMethod: "GET", .accessControlRequestHeaders: "Authorization"], to: "/ok")
                #expect(preflight.status.code == 200 && preflight.headers[.accessControlAllowOrigin] == "https://example.test")
                #expect(preflight.headers[.accessControlAllowMethods] == "GET, HEAD, OPTIONS")
                #expect(preflight.headers[.init("X-Private-Middleware")!] == nil)
                let head = try await client.send(.head, to: "/denied")
                #expect(head.status.code == 401 && head.headers[.wwwAuthenticate] == "Bearer realm=\"example\"")
                #expect(try await head.body.data()?.isEmpty != false)
                let (_, events, logs) = record.snapshot
                let failures = events.filter { $0.category != .authenticationDenied && $0.category != .auditDenied }
                #expect(failures.count == captures + 1)
                #expect(Set(failures.map(\.requestID)).count == failures.count)
                #expect(events.filter { $0.category == .authenticationDenied }.count == 2)
                #expect(events.filter { $0.category == .auditDenied }.count == 1)
                #expect(events.filter { $0.category == .authenticationDenied || $0.category == .auditDenied }.allSatisfy { event in
                    failures.contains { $0.requestID == event.requestID && $0.status == event.status }
                })
                #expect(logs.count == events.count)
                #expect(logs.allSatisfy { Set($0.keys) == ["message", "category", "status", "request_id"] && $0["message"] == "host_policy_event" })
                #expect(!String(decoding: try JSONEncoder().encode(logs), as: UTF8.self).contains(secret))
                #expect(record.snapshot.0 == captures + 2) // success + failures + HEAD, preflight short-circuits
                print("R3_LOGS " + String(decoding: try JSONEncoder().encode(logs), as: UTF8.self))
                print("R3_COMPOSITION environment=\(environmentName) failures=\(captures) head=1 preflight=1 sessions=true auth=true side_effects=\(record.snapshot.0)")
            }
        }
    }
}
