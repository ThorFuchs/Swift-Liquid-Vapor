// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON
import Liquid

/// Turns a trusted application `Encodable` model into a Liquid render context.
///
/// The conversion is Swift-Liquid's own JSON bridge, `LiquidObject(encoding:)`:
/// Swift-JSON's `JSONValueEncoder` builds the value without reflection, and
/// Liquid converts it under a number policy (ADR-007). The model must encode
/// as an object. With the default ``LiquidJSONNumberPolicy/standard`` policy,
/// integers must fit `Int64` and non-finite numbers are errors; nothing is
/// rounded or dropped silently. Model size and depth are bounded by
/// `options.limits`.
///
/// Arbitrary custom `Encodable` code runs on the caller's executor; this is not
/// a sandbox for hostile `Codable` implementations.
public struct LiquidVaporContextEncoder: Sendable {
    /// The adapter's default coding options: Swift-JSON's `.balanced` limits,
    /// `Date` as ISO 8601 text (which Liquid's `date` filter reads) and `Data`
    /// as Base64.
    public static let defaultOptions = JSONCodingOptions(dateStrategy: .iso8601)

    /// Swift-JSON coding options: limits, date and data strategies, user info.
    public let options: JSONCodingOptions
    /// How JSON numbers become Liquid integers and floats.
    public let numbers: LiquidJSONNumberPolicy

    public init(options: JSONCodingOptions = Self.defaultOptions, numbers: LiquidJSONNumberPolicy = .standard) {
        self.options = options
        self.numbers = numbers
    }

    /// Encodes `value` and converts it into a Liquid object.
    /// - Throws: A Liquid JSON conversion failure (also when the model does not
    ///   encode as an object, naming the JSON Pointer of a rejected number), the
    ///   model's own error, or `CancellationError`.
    public func encode<T: Encodable>(_ value: T) throws -> LiquidObject {
        try Task.checkCancellation()
        let object = try LiquidObject(encoding: value, options: options, numbers: numbers)
        try Task.checkCancellation()
        return object
    }
}
