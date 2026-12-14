// SPDX-License-Identifier: Apache-2.0
import Foundation
import Liquid
import Vapor

/// Vapor 4 adapter. No mutable shared request state, implicit template I/O,
/// request-data exposure, or modification to standard Liquid output semantics.
public struct LiquidVaporRenderer: ViewRenderer, Sendable {
    public let engine: LiquidEngine
    public let templates: LiquidVaporTemplates
    public let encoder: LiquidVaporContextEncoder
    /// The event loop that completes the `EventLoopFuture` returned by Vapor 4's
    /// `ViewRenderer` requirement. `for(_:)` rebinds it to the request's loop.
    public let eventLoop: any EventLoop

    public init(
        engine: LiquidEngine = .init(),
        templates: LiquidVaporTemplates,
        encoder: LiquidVaporContextEncoder = .init(),
        eventLoop: any EventLoop = MultiThreadedEventLoopGroup.singleton.next()
    ) {
        self.engine = engine
        self.templates = templates
        self.encoder = encoder
        self.eventLoop = eventLoop
    }

    /// Binds the renderer to the request's event loop. The request is never
    /// projected into template data.
    public func `for`(_ request: Request) -> any ViewRenderer {
        Self(engine: engine, templates: templates, encoder: encoder, eventLoop: request.eventLoop)
    }

    /// Vapor 4's `ViewRenderer` requirement. The model is encoded before the future
    /// is created; rendering itself runs as a task that completes on `eventLoop`.
    public func render<E: Encodable>(_ name: String, _ context: E) -> EventLoopFuture<View> {
        let values: LiquidObject
        do {
            values = try encoder.encode(context)
        } catch {
            return eventLoop.makeFailedFuture(error)
        }
        let renderer = self
        return eventLoop.makeFutureWithTask {
            try await renderer.renderLiquid(name, context: values)
        }
    }

    /// Convert an Encodable keyed model to an exact, bounded LiquidObject, then render.
    public func render<E: Encodable>(_ name: String, _ context: E) async throws -> View {
        try Task.checkCancellation()
        let parsed = try templates.template(named: name)
        let values = try encoder.encode(context)
        let output = try await engine.render(parsed, context: values, templates: templates.compiled)
        return try Self.finalizeView(output)
    }

    /// Optional API for applications that already construct a typed LiquidObject.
    /// Kept separately named because LiquidObject is intentionally not Encodable.
    public func renderLiquid(_ name: String, context: LiquidObject) async throws -> View {
        try Task.checkCancellation()
        let parsed = try templates.template(named: name)
        let output = try await engine.render(parsed, context: context, templates: templates.compiled)
        return try Self.finalizeView(output)
    }

    /// Both entry points publish through the same checked String-to-View boundary.
    static func finalizeView(_ output: String) throws -> View {
        try Task.checkCancellation()
        var buffer = ByteBufferAllocator().buffer(capacity: output.utf8.count)
        buffer.writeString(output)
        try Task.checkCancellation()
        return View(data: buffer)
    }
}

extension Application.Views.Provider {
    /// Installs a `LiquidVaporRenderer` for `app.view` and `req.view`:
    /// `app.views.use(.liquid(templates))`.
    public static func liquid(
        _ templates: LiquidVaporTemplates,
        engine: LiquidEngine = .init(),
        encoder: LiquidVaporContextEncoder = .init()
    ) -> Self {
        .init { app in
            app.views.use { app in
                LiquidVaporRenderer(engine: engine, templates: templates, encoder: encoder,
                                    eventLoop: app.eventLoopGroup.next())
            }
        }
    }
}
