// SPDX-License-Identifier: Apache-2.0
import Foundation
import Logging
import Vapor
import VaporTesting

// Vapor 4 counterparts of the Vapor 5 test helpers used on `main`, so the test bodies
// stay the same on both release lines (ADR-006).

enum TestServerMode { case inMemory, running }

struct LiveTestOptions {
    /// Connections per host for the live client; concurrent tests need more than the default.
    var maximumConnections = 8
}

struct TestResponse: Sendable {
    let status: HTTPStatus
    let headers: HTTPHeaders
    let body: ByteBuffer
}

struct TestClient: Sendable {
    fileprivate let send: @Sendable (String, HTTPHeaders) async throws -> TestResponse
    func get(_ path: String, headers: KeyValuePairs<HTTPHeaders.Name, String> = [:]) async throws -> TestResponse {
        var fields = HTTPHeaders()
        for (name, value) in headers { fields.add(name: name, value: value) }
        return try await send(path, fields)
    }
}

/// Runs `test` with a Vapor 4 application whose views use `renderer`, then shuts it down.
@discardableResult
func withApp<T>(
    environment: Environment = .testing,
    logger: Logger? = nil,
    renderer: (any ViewRenderer & Sendable)? = nil,
    _ test: (Application) async throws -> T
) async throws -> T {
    let app = try await Application.make(environment)
    if let logger { app.logger = logger }
    if let renderer { app.views.use { _ in renderer } }
    do {
        let result = try await test(app)
        try await app.asyncShutdown()
        return result
    } catch {
        try? await app.asyncShutdown()
        throw error
    }
}

extension Application {
    /// `.inMemory` uses Vapor's in-memory responder. `.running` starts one real server on an
    /// ephemeral local port for the whole body and sends requests through `app.client`.
    func testing(
        _ mode: TestServerMode = .inMemory,
        options: LiveTestOptions = .init(),
        _ body: (TestClient) async throws -> Void
    ) async throws {
        switch mode {
        case .inMemory:
            let tester = try self.testing(method: .inMemory)
            try await body(TestClient { path, headers in
                let response = try await tester.sendRequest(.GET, path, headers: headers)
                return TestResponse(status: response.status, headers: response.headers, body: response.body)
            })
        case .running:
            self.http.client.configuration.connectionPool.concurrentHTTP1ConnectionsPerHostSoftLimit =
                options.maximumConnections
            try await self.server.start(address: .hostname("127.0.0.1", port: 0))
            do {
                guard let port = self.http.server.shared.localAddress?.port else {
                    throw Abort(.internalServerError, reason: "No local port")
                }
                let client = self.client
                try await body(TestClient { path, headers in
                    let response = try await client.get(URI(string: "http://127.0.0.1:\(port)\(path)"),
                                                        headers: headers)
                    return TestResponse(status: response.status, headers: response.headers,
                                        body: response.body ?? ByteBuffer())
                })
                await self.server.shutdown()
            } catch {
                await self.server.shutdown()
                throw error
            }
        }
    }
}

extension ByteBuffer {
    func data() async throws -> Data? { Data(buffer: self) }
}

extension View {
    /// Vapor 4 stores a `ByteBuffer`, Vapor 5 `Data`; the tests compare bytes.
    var bytes: Data { Data(buffer: data) }
}
