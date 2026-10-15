// SPDX-License-Identifier: Apache-2.0
import Foundation

/// Adapter-only errors. Native Liquid, Vapor, and cancellation failures remain unchanged.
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
    case invalidEncodingConfiguration
    case modelNotKeyed
    case invalidContainer(String)
    case duplicateModelKey(String)
    case unsupportedModelType(String)
    case modelNumberOutOfRange(String)
    case nonfiniteModelNumber(String)
    case modelValueCapacityExceeded
    case modelDepthExceeded
    case modelStringCapacityExceeded
    case modelEncodedNothing(String)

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
        case .invalidEncodingConfiguration: "Model encoding limits must be positive; depth must not exceed 128"
        case .modelNotKeyed: "The model must encode as a keyed object"
        case .invalidContainer(let message): "Invalid model encoding container: \(message)"
        case .duplicateModelKey(let key): "Duplicate model key: \(key)"
        case .unsupportedModelType(let name): "Unsupported model type: \(name)"
        case .modelNumberOutOfRange(let path): "Model integer outside Liquid Int range at \(path)"
        case .nonfiniteModelNumber(let path): "Non-finite model number at \(path)"
        case .modelValueCapacityExceeded: "Model values exceed capacity"
        case .modelDepthExceeded: "Model nesting exceeds capacity"
        case .modelStringCapacityExceeded: "Model UTF-8 bytes exceed capacity"
        case .modelEncodedNothing(let path): "Model emitted no value at \(path)"
        }
    }
}
