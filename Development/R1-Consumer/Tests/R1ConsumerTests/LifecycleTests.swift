// SPDX-License-Identifier: Apache-2.0
import Foundation
import R1Consumer
import Testing
import VaporTesting

@Suite struct PublicConsumerLifecycleTests {
    @Test func publicExampleServesTCPAndShutsDown() async throws {
        let app = try makeExampleApplication(environment: .testing)
        do {
            try await app.testing(.running) { client in
                let response = try await client.get("/greeting")
                #expect(response.status.code == 200)
                #expect(response.headers.contentType == .html)
                #expect(try await response.body.data() == Data("<h1>Hello, Ada!</h1>".utf8))
            }
        } catch {
            try await app.shutdown()
            throw error
        }
        try await app.shutdown()
    }
}
