// SPDX-License-Identifier: Apache-2.0
import Foundation
import Liquid
import Testing

@testable import LiquidVapor

@Suite("Checked Encodable to LiquidObject conversion")
struct ContextEncodingTests {
    struct Customer: Encodable {
        let id: Int
        let name: String
        let active: Bool
        let roles: [String]
        let score: Double
    }

    @Test func ordinaryModel() throws {
        let encoded = try LiquidVaporContextEncoder().encode(
            Customer(id: 42, name: "Ada", active: true, roles: ["admin", "author"], score: 0.5)
        )
        #expect(encoded["id"] == .integer(42))
        #expect(encoded["name"] == .string("Ada"))
        #expect(encoded["active"] == .bool(true))
        #expect(encoded["roles"] == .array([.string("admin"), .string("author")]))
        #expect(encoded["score"] == .number(0.5))
    }

    @Test func nestedCollections() throws {
        struct Inner: Encodable { let tags: [String: [Int]] }
        let encoded = try LiquidVaporContextEncoder().encode(Inner(tags: ["first": [1, 2]]))
        #expect(
            encoded["tags"]
                == .object(
                    LiquidObject([
                        .init("first", .array([.integer(1), .integer(2)]))
                    ])))
    }

    @Test func rejectsNonObjectRoot() {
        #expect(throws: LiquidVaporError.modelNotKeyed) {
            try LiquidVaporContextEncoder().encode([1, 2, 3])
        }
    }

    @Test func rejectsOverflowingUnsignedInteger() {
        struct Item: Encodable { let value: UInt64 }
        #expect(throws: LiquidVaporError.modelNumberOutOfRange("value")) {
            try LiquidVaporContextEncoder().encode(Item(value: .max))
        }
    }

    @Test func rejectsNonfiniteDouble() {
        struct Item: Encodable { let value: Double }
        #expect(throws: LiquidVaporError.nonfiniteModelNumber("value")) {
            try LiquidVaporContextEncoder().encode(Item(value: .infinity))
        }
    }

    @Test func rejectsFoundationDateUnlessStrategyDefined() {
        struct Item: Encodable { let date: Date }
        #expect(throws: LiquidVaporError.unsupportedModelType("Date requires an explicit application strategy")) {
            try LiquidVaporContextEncoder().encode(Item(date: Date(timeIntervalSince1970: 0)))
        }
    }

    @Test func missingOptionalIsNotExplicitNil() throws {
        struct Item: Encodable {
            let optional: String? = nil
            enum CodingKeys: String, CodingKey { case optional, explicitNull }
            func encode(to encoder: any Encoder) throws {
                var container = encoder.container(keyedBy: CodingKeys.self)
                try container.encodeIfPresent(optional, forKey: .optional)
                try container.encodeNil(forKey: .explicitNull)
            }
        }
        let value = try LiquidVaporContextEncoder().encode(Item())
        #expect(value["optional"] == nil)
        #expect(value["explicitNull"] == .null)
    }

    @Test func duplicateEncodedKeysAreRejected() {
        struct Duplicate: Encodable {
            enum Key: String, CodingKey { case value }
            func encode(to encoder: any Encoder) throws {
                var keyed = encoder.container(keyedBy: Key.self)
                try keyed.encode("one", forKey: .value)
                try keyed.encode("two", forKey: .value)
            }
        }
        #expect(throws: LiquidVaporError.duplicateModelKey("value")) {
            try LiquidVaporContextEncoder().encode(Duplicate())
        }
    }

    @Test func unicodeScalarDistinctKeysSurviveEncoding() throws {
        struct Keys: Encodable {
            struct Key: CodingKey {
                let stringValue: String
                var intValue: Int? { nil }
                init(_ value: String) { stringValue = value }
                init?(stringValue: String) { self.init(stringValue) }
                init?(intValue: Int) { return nil }
            }
            func encode(to encoder: any Encoder) throws {
                var keyed = encoder.container(keyedBy: Key.self)
                try keyed.encode(1, forKey: .init("é"))
                try keyed.encode(2, forKey: .init("e\u{301}"))
            }
        }
        let result = try LiquidVaporContextEncoder().encode(Keys())
        #expect(result.entries.count == 2)
        #expect(result["é"] == 1)
        #expect(result["e\u{301}"] == 2)
        #expect(!result.entries[0].key.utf8.elementsEqual(result.entries[1].key.utf8))
    }

    @Test func finiteNodeAndStringQuotas() {
        struct Item: Encodable { let name: String }
        #expect(throws: LiquidVaporError.modelStringCapacityExceeded) {
            try LiquidVaporContextEncoder(limits: .init(maxUTF8Bytes: 3)).encode(Item(name: "long"))
        }
        #expect(throws: LiquidVaporError.modelValueCapacityExceeded) {
            try LiquidVaporContextEncoder(limits: .init(maxNodes: 1)).encode(Item(name: "a"))
        }
    }

    @Test func invalidLimits() {
        #expect(throws: LiquidVaporError.invalidEncodingConfiguration) {
            try LiquidVaporContextEncoder(limits: .init(maxNodes: 0)).encode(
                Customer(
                    id: 0, name: "X", active: true, roles: [], score: 0.0
                ))
        }
    }
}
