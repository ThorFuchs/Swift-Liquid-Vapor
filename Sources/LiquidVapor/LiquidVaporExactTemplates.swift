// SPDX-License-Identifier: Apache-2.0
import Liquid

/// Explicit, immutable templates whose names retain their exact UTF-8 spelling.
/// The registry is an identity mechanism, not an authorization or placement policy.
public struct LiquidVaporExactTemplates: Sendable {
    public typealias Source = LiquidVaporTemplates.Source

    /// The same registry is used for root and nested partial resolution.
    public let registry: LiquidTemplateRegistry
    public let syntaxMode: LiquidSyntaxMode
    public let extensionProfile: LiquidExtensionProfile
    private let maxNameUTF8Bytes: Int

    /// Parses all sources under one explicit profile and admits the complete bundle.
    /// Source capacity includes the complete registry plus its largest possible root.
    public init(
        _ sources: [Source],
        syntaxMode: LiquidSyntaxMode = .lax,
        extensionProfile: LiquidExtensionProfile = .standard,
        limits: LiquidLimits = .default,
        maxTemplates: Int = 512,
        maxNameUTF8Bytes: Int = 1024,
        maxTotalNameUTF8Bytes: Int = 262_144
    ) throws {
        try Task.checkCancellation()
        guard maxTemplates > 0, sources.count <= maxTemplates else { throw LiquidVaporError.tooManyTemplates }
        guard limits.sourceBytes > 0 else { throw LiquidVaporError.templateSourceCapacityExceeded }
        guard maxNameUTF8Bytes > 0, maxTotalNameUTF8Bytes >= 0 else { throw LiquidVaporError.templateNameCapacityExceeded }
        var total = 0
        var longest = 0
        var entries: [LiquidTemplateRegistry.Entry] = []
        entries.reserveCapacity(sources.count)
        for source in sources {
            try Task.checkCancellation()
            try Self.checkNameBytes(source.name, maximum: maxNameUTF8Bytes)
            try LiquidVaporTemplates.validateName(source.name)
            let bytes = source.text.utf8.count
            guard bytes <= limits.sourceBytes - total else { throw LiquidVaporError.templateSourceCapacityExceeded }
            total += bytes
            longest = max(longest, bytes)
            let parsed = try LiquidTemplate(source.text, syntaxMode: syntaxMode,
                                            extensionProfile: extensionProfile, limits: limits)
            entries.append(.init(source.name, .parsed(parsed)))
        }
        guard longest <= limits.sourceBytes - total else { throw LiquidVaporError.templateSourceCapacityExceeded }
        self.registry = try LiquidTemplateRegistry(entries, limits: .init(
            entryCount: maxTemplates, totalNameUTF8Bytes: maxTotalNameUTF8Bytes,
            nameUTF8Bytes: maxNameUTF8Bytes))
        self.syntaxMode = syntaxMode
        self.extensionProfile = extensionProfile
        self.maxNameUTF8Bytes = maxNameUTF8Bytes
    }

    /// Selects the exact root spelling, then the exact `.liquid` suffix on a miss.
    public func template(named name: String) throws -> LiquidTemplate {
        try Task.checkCancellation()
        try Self.checkNameBytes(name, maximum: maxNameUTF8Bytes)
        try LiquidVaporTemplates.validateName(name)
        guard let selected = try registry.resolve(name) else { throw LiquidVaporError.templateNotFound(name) }
        guard case .parsed(let template) = selected.content else {
            // The bundle only constructs parsed entries.
            throw LiquidVaporExactError.incompatibleTemplateProfile
        }
        return template
    }

    private static func checkNameBytes(_ name: String, maximum: Int) throws {
        var remaining = maximum
        var untilPoll = 0
        for _ in name.utf8 {
            if untilPoll == 0 { try Task.checkCancellation(); untilPoll = 64 }
            guard remaining > 0 else { throw LiquidVaporError.templateNameCapacityExceeded }
            remaining -= 1
            untilPoll -= 1
        }
        try Task.checkCancellation()
    }
}
