// SPDX-License-Identifier: Apache-2.0
import Foundation
import LiquidVapor
import Testing
import Vapor
import VaporTesting

private actor SuspendedFilterGate {
    private var continuation: CheckedContinuation<Void, Never>?
    private(set) var wasReleased = false
    private(set) var parkedCount = 0
    private(set) var observedCancellation = false

    func park() async {
        await withCheckedContinuation { continuation in
            self.continuation = continuation
            parkedCount += 1
        }
    }

    func waitForParkedFilter() async throws {
        let deadline = ContinuousClock.now.advanced(by: .seconds(10))
        while continuation == nil {
            if ContinuousClock.now >= deadline { throw CancellationError() }
            try await Task.sleep(for: .milliseconds(1))
        }
    }

    func release() {
        wasReleased = true
        continuation?.resume()
        continuation = nil
    }

    func recordCancellation() { observedCancellation = true }
}

@Suite struct SuspendedCancellationTests {
    struct Model: Encodable, Sendable { let value: String }

    @Test func cancellingAnAlreadySuspendedFilterReturnsNoViewOverTCP() async throws {
        let gate = SuspendedFilterGate()
        let renderer = try LiquidVaporRenderer(
            engine: .init(filters: [.init("park") { value, _, _ in
                await gate.park()
                try Task.checkCancellation()
                return value
            }]),
            templates: .init([.init("root", "prefix{{ value | park }}suffix")]))
        try await withApp(services: .init(viewRenderer: .provided(renderer))) { app in
            app.get("cancel-suspended") { _ async throws -> View in
                let render = Task { try await renderer.render("root", Model(value: "sensitive-model")) }
                do {
                    // Actor re-entry sees the stored continuation only after park() has suspended.
                    try await gate.waitForParkedFilter()
                } catch {
                    render.cancel()
                    await gate.release()
                    throw error
                }
                render.cancel()
                await gate.release()
                do {
                    let unexpected = try await render.value
                    Issue.record("Suspended cancelled render published a View")
                    return unexpected
                } catch is CancellationError {
                    await gate.recordCancellation()
                    throw CancellationError()
                } catch {
                    Issue.record("Suspended cancelled render threw a different error")
                    throw error
                }
            }
            try await app.testing(.running) { client in
                let response = try await client.get("/cancel-suspended")
                #expect(response.status.code == 500)
                #expect(response.headers.contentType == .json)
                let bytes = try #require(try await response.body.data())
                let body = String(decoding: bytes, as: UTF8.self)
                #expect(!body.contains("prefix") && !body.contains("suffix") && !body.contains("sensitive-model"))
                #expect(await gate.wasReleased)
                #expect(await gate.parkedCount == 1)
                #expect(await gate.observedCancellation)
                print("R1_SUSPENDED_CANCEL status=500 content_type=\(response.headers[.contentType] ?? "") body_utf8=\(bytes.base64EncodedString())")
            }
        }
    }
}
