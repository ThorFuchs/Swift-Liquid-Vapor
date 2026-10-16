// SPDX-License-Identifier: Apache-2.0
import Liquid
import Testing
import Vapor

@testable import LiquidVapor

@Suite("Native cancellation at admission and publication boundaries")
struct PublicationBoundaryTests {
    enum UnexpectedEncoding: Error { case invoked }
    struct MustNotEncode: Encodable, Sendable {
        func encode(to encoder: any Encoder) throws { throw UnexpectedEncoding.invoked }
    }

    @Test func alreadyCancelledTaskNeverEntersHostEncoding() async throws {
        let templates = try LiquidVaporTemplates([.init("root", "{{ value }}")])
        let renderer = LiquidVaporRenderer(templates: templates)
        let task = Task {
            withUnsafeCurrentTask { $0?.cancel() }
            return try await renderer.render("root", MustNotEncode())
        }
        await #expect(throws: CancellationError.self) { try await task.value }
    }

    @Test func cancellationAfterRealEngineOutputPublishesNoView() async throws {
        let templates = try LiquidVaporTemplates([.init("root", "<p>{{ value }}</p>")])
        let engine = LiquidEngine()
        let task = Task {
            let output = try await engine.render(
                try templates.template(named: "root"), context: ["value": "é👋"], templates: templates.compiled)
            #expect(Array(output.utf8) == Array("<p>é👋</p>".utf8))
            withUnsafeCurrentTask { $0?.cancel() }
            // Execute the actual final publication function used by both renderer APIs.
            return try LiquidVaporRenderer.finalizeView(output)
        }
        await #expect(throws: CancellationError.self) { try await task.value }
    }
}
