// SPDX-License-Identifier: Apache-2.0
import Foundation

/// Adapter-only errors for template bundles. Native Liquid failures (including
/// JSON conversion failures from context encoding), Vapor, model and
/// cancellation failures pass through unchanged.
public enum LiquidVaporError: Error, Sendable, Equatable, CustomStringConvertible {
    case emptyTemplateName
    case invalidTemplateName(String)
    case duplicateTemplateName(String)
    case ambiguousTemplateAlias(String)
    case templateNotFound(String)
    case tooManyTemplates
    case templateSourceCapacityExceeded
    case templateNameCapacityExceeded
    case invalidTemplateUTF8(String)

    public var description: String {
        switch self {
        case .emptyTemplateName: "Template name must not be empty"
        case .invalidTemplateName(let name): "Invalid template name: \(name)"
        case .duplicateTemplateName(let name): "Duplicate template name: \(name)"
        case .ambiguousTemplateAlias(let name): "Ambiguous template alias: \(name)"
        case .templateNotFound(let name): "Template not found: \(name)"
        case .tooManyTemplates: "Template count exceeds capacity"
        case .templateSourceCapacityExceeded: "Template source bytes exceed capacity"
        case .templateNameCapacityExceeded: "Template name bytes exceed capacity"
        case .invalidTemplateUTF8(let name): "Invalid UTF-8 template source: \(name)"
        }
    }
}
