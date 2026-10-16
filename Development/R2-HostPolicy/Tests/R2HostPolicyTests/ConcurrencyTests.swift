// SPDX-License-Identifier: Apache-2.0
import Foundation
import LiquidVapor
import R2HostPolicy
import Testing
import Vapor
import VaporTesting

private actor Rendezvous {
    var arrivals = 0
    var suspended: CheckedContinuation<Void, Never>?
    var cancellationObserved = false
    func overlap() async throws {
        arrivals += 1
        let deadline = ContinuousClock.now.advanced(by: .seconds(15))
        while arrivals < 17 {
            if ContinuousClock.now >= deadline { throw CancellationError() }
            try await Task.sleep(for: .milliseconds(2))
        }
    }
    func park() async { await withCheckedContinuation { suspended = $0 } }
    func waitForPark() async throws {
        let deadline = ContinuousClock.now.advanced(by: .seconds(15))
        while suspended == nil {
            if ContinuousClock.now >= deadline { throw CancellationError() }
            try await Task.sleep(for: .milliseconds(2))
        }
    }
    func release() { suspended?.resume(); suspended = nil }
    func cancelled() { cancellationObserved = true }
}

@Suite("R2 host cancellation and overlapping TCP requests", .serialized)
struct ConcurrencyTests {
    struct Model: Encodable, Sendable { let value: String }
    struct Principal: Authenticatable { let secret: String }
    enum Failure: Error { case callback }

    @Test func suspendedCancellationPreservesTypedBoundaryAndSafe503() async throws {
        let gate = Rendezvous()
        let renderer = try LiquidVaporRenderer(engine: .init(filters: [
            .init("park") { value, _, _ in
                await gate.park()
                try Task.checkCancellation()
                return value
            },
        ]), templates: .init([.init("root", "PREFIX{{ value | park }}SUFFIX")]))
        try await withApp(logger: HostErrorPolicy.logger(), services: .init(viewRenderer: .provided(renderer))) { app in
            app.middleware = HostErrorPolicy.pipeline(reviewed: [], metadata: { _, _ in .init(challenge: .bearer) }, export: { event in
                #expect(event.category == .cancelled && event.status == 503)
            })
            app.get("cancel") { _ async throws -> View in
                let render = Task { try await renderer.render("root", Model(value: "private-cancel-model")) }
                do { try await gate.waitForPark() }
                catch { render.cancel(); await gate.release(); throw error }
                render.cancel()
                await gate.release()
                do {
                    let unexpected = try await render.value
                    Issue.record("Cancelled suspended render published a View")
                    return unexpected
                } catch is CancellationError {
                    await gate.cancelled()
                    throw CancellationError()
                } catch {
                    Issue.record("Expected a typed CancellationError from suspended render")
                    throw error
                }
            }
            try await app.testing(.running) { client in
                let response = try await client.get("/cancel")
                let bytes = try #require(try await response.body.data())
                #expect(response.status.code == 503 && response.headers.contentType == .json)
                let body = String(decoding: bytes, as: UTF8.self)
                #expect(body.contains("\"code\":\"cancelled\""))
                #expect(!body.contains("PREFIX") && !body.contains("SUFFIX") && !body.contains("private-"))
                #expect(await gate.cancellationObserved)
                print("R2_CANCELLATION confirmed_suspension=true typed_cancellation=true status=503 body_base64=\(bytes.base64EncodedString())")
            }
        }
    }

    @Test func sixteenSuccessesAndOneFailureOverlapOverTCP() async throws {
        let gate = Rendezvous()
        let probes = ["request", "headers", "cookie", "authorization", "auth.secret", "session.secret"]
        let renderer = try LiquidVaporRenderer(engine: .init(filters: [
            .init("overlap") { value, _, _ in
                try await gate.overlap()
                if value == .string("failed") { throw Failure.callback }
                return value
            },
        ]), templates: .init([.init("root", "{{ value | overlap }}" + probes.map { "|{{ \($0) }}" }.joined())]))
        try await withApp(logger: HostErrorPolicy.logger(), services: .init(viewRenderer: .provided(renderer))) { app in
            app.middleware = HostErrorPolicy.pipeline(reviewed: [app.sessionsMiddleware], metadata: { _, _ in .init(challenge: .bearer) }, export: { event in #expect(event.status == 500) })
            app.get("concurrent", ":value") { request async throws -> View in
                let value = try #require(request.parameters.get("value"))
                request.auth.login(Principal(secret: "private-auth-" + value))
                request.session.data["secret"] = "private-session-" + value
                #expect(request.auth.get(Principal.self)?.secret == "private-auth-" + value)
                #expect(request.session.data["secret"] == "private-session-" + value)
                #expect(request.headers[.authorization] == "private-token-" + value)
                #expect(request.headers[.cookie]?.contains("private-cookie-" + value) == true)
                #expect(request.headers[.userAgent] == "private-agent-" + value)
                return try await app.viewRenderer.for(request).render("root", Model(value: value))
            }
            var options = LiveTestOptions()
            options.clientOptions.configuration = .init()
            options.clientOptions.configuration?.connectionPool.concurrentHTTP1ConnectionsPerHostSoftLimit = 32
            try await app.testing(.running, options: options) { client in
                let results = try await withThrowingTaskGroup(of: String.self, returning: Set<String>.self) { tasks in
                    for index in 0..<17 {
                        tasks.addTask {
                            let value = index == 16 ? "failed" : "user\(index)"
                            let response = try await client.get("/concurrent/\(value)", headers: [
                                .authorization: "private-token-" + value, .userAgent: "private-agent-" + value,
                                .cookie: "vapor-session=private-cookie-" + value])
                            let bytes = try #require(try await response.body.data())
                            let body = String(decoding: bytes, as: UTF8.self)
                            #expect(!body.contains("private-"))
                            #expect(!response.headers.contains { $0.value.contains("private-") })
                            if index == 16 {
                                #expect(response.status.code == 500 && response.headers.contentType == .json)
                                return "safe-failure"
                            }
                            #expect(response.status.code == 200 && response.headers.contentType == .html)
                            #expect(bytes == Data((value + String(repeating: "|", count: probes.count)).utf8))
                            return body
                        }
                    }
                    var results = Set<String>()
                    for try await result in tasks { results.insert(result) }
                    return results
                }
                #expect(results.count == 17)
                #expect(await gate.arrivals == 17)
                print("R2_CONCURRENCY TCP overlap=17 successes=16 safe_failure=1 exact_bytes=true")
            }
        }
    }
}
