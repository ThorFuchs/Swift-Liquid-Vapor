// SPDX-License-Identifier: Apache-2.0
import Liquid
import Vapor

/// Errors specific to the additive exact-name renderer.
public enum LiquidVaporExactError: Error, Sendable, Equatable {
    /// The selected template profile cannot be used by this render operation.
    case incompatibleTemplateProfile
}

/// Exact-name Vapor renderer and explicit typed rich rendering service.
/// The host owns provenance, placement, logging and the lifetime of its inputs.
public struct LiquidVaporExactRenderer: ViewRenderer, Sendable {
    public let engine: LiquidEngine
    public let templates: LiquidVaporExactTemplates
    public let encoder: LiquidVaporContextEncoder
    /// The event loop that completes the `EventLoopFuture` returned by Vapor 4's
    /// `ViewRenderer` requirement. `for(_:)` rebinds it to the request's loop.
    public let eventLoop: any EventLoop

    public init(engine: LiquidEngine = .init(), templates: LiquidVaporExactTemplates,
                encoder: LiquidVaporContextEncoder = .init(),
                eventLoop: any EventLoop = MultiThreadedEventLoopGroup.singleton.next()) {
        self.engine = engine
        self.templates = templates
        self.encoder = encoder
        self.eventLoop = eventLoop
    }

    public func `for`(_ request: Request) -> any ViewRenderer {
        Self(engine: engine, templates: templates, encoder: encoder, eventLoop: request.eventLoop)
    }

    /// Vapor 4's `ViewRenderer` requirement for standard-profile Encodable models.
    public func render<E: Encodable>(_ name: String, _ context: E) -> EventLoopFuture<View> {
        guard templates.extensionProfile == .standard else {
            return eventLoop.makeFailedFuture(LiquidVaporExactError.incompatibleTemplateProfile)
        }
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

    /// The async entry point accepts standard-profile Encodable models.
    public func render<E: Encodable>(_ name: String, _ context: E) async throws -> View {
        try Task.checkCancellation()
        guard templates.extensionProfile == .standard else { throw LiquidVaporExactError.incompatibleTemplateProfile }
        let template = try templates.template(named: name)
        let values = try encoder.encode(context)
        let output = try await engine.render(template, context: values, registry: templates.registry,
                                             syntaxMode: templates.syntaxMode)
        return try LiquidVaporRenderer.finalizeView(output)
    }

    /// Renders an ordinary typed context under the standard profile.
    public func renderLiquid(_ name: String, context: LiquidObject) async throws -> View {
        try Task.checkCancellation()
        guard templates.extensionProfile == .standard else { throw LiquidVaporExactError.incompatibleTemplateProfile }
        let template = try templates.template(named: name)
        let output = try await engine.render(template, context: context, registry: templates.registry,
                                             syntaxMode: templates.syntaxMode)
        return try LiquidVaporRenderer.finalizeView(output)
    }

    /// Renders the actual admitted Liquid system environment under its explicit profile.
    /// This does not certify Content issuance, HTML placement, or response lifetime.
    public func renderRich(_ name: String, environment: LiquidSystemEnvironment) async throws -> View {
        try Task.checkCancellation()
        guard templates.extensionProfile == .closedSystemV1 else { throw LiquidVaporExactError.incompatibleTemplateProfile }
        let template = try templates.template(named: name)
        let output = try await engine.render(template, environment: environment, registry: templates.registry)
        return try LiquidVaporRenderer.finalizeView(output)
    }
}
