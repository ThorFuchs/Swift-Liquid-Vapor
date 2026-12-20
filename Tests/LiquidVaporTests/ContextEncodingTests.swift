// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON
import Liquid
import Testing

@testable import LiquidVapor

/// The adapter's contract on top of Swift-Liquid's JSON bridge (ADR-007). The
/// conversion itself is tested in Swift-Liquid and Swift-JSON.
@Suite("Encodable models become Liquid contexts through Liquid's JSON bridge")
struct ContextEncodingTests {
    struct Customer: Encodable {
        let id: Int
        let name: String
        let active: Bool
        let roles: [String]
        let score: Double
    }
    struct Box<T: Encodable>: Encodable { let value: T }

    @Test func ordinaryModelKeepsMemberOrder() throws {
        let encoded = try LiquidVaporContextEncoder().encode(
            Customer(id: 42, name: "Ada", active: true, roles: ["admin", "author"], score: 0.5)
        )
        #expect(encoded.entries.map(\.key) == ["id", "name", "active", "roles", "score"])
        #expect(encoded["id"] == .integer(42))
        #expect(encoded["name"] == .string("Ada"))
        #expect(encoded["active"] == .bool(true))
        #expect(encoded["roles"] == .array([.string("admin"), .string("author")]))
        #expect(encoded["score"] == .number(0.5))
    }

    @Test func nestedCollections() throws {
        struct Inner: Encodable { let tags: [String: [Int]] }
        let encoded = try LiquidVaporContextEncoder().encode(Inner(tags: ["first": [1, 2]]))
        #expect(encoded["tags"] == .object(LiquidObject([.init("first", .array([.integer(1), .integer(2)]))])))
    }

    @Test func rejectsNonObjectRoot() {
        #expect(throws: LiquidJSONError.self) { try LiquidVaporContextEncoder().encode([1, 2, 3]) }
    }

    @Test func integersAreExactInt64() throws {
        let encoder = LiquidVaporContextEncoder()
        #expect(try encoder.encode(Box(value: Int64.min))["value"] == .integer(.min))
        #expect(try encoder.encode(Box(value: UInt64(Int64.max)))["value"] == .integer(.max))
        let error = #expect(throws: LiquidJSONError.self) { try encoder.encode(Box(value: UInt64.max)) }
        #expect(error?.pointer == "/value")
    }

    @Test func nearestDoublePolicyIsOptIn() throws {
        let value = try LiquidVaporContextEncoder(numbers: .nearestDouble).encode(Box(value: UInt64.max))["value"]
        #expect(value == .number(Double(UInt64.max)))
    }

    @Test func rejectsNonfiniteNumbers() {
        for value in [Double.infinity, -.infinity, .nan] {
            #expect(throws: (any Error).self) { try LiquidVaporContextEncoder().encode(Box(value: value)) }
        }
    }

    @Test func datesDefaultToISO8601TextThatTheDateFilterReads() throws {
        let encoded = try LiquidVaporContextEncoder().encode(Box(value: Date(timeIntervalSince1970: 0)))
        guard case .string(let text) = encoded["value"] else {
            Issue.record("Expected ISO 8601 text, got \(String(describing: encoded["value"]))")
            return
        }
        #expect(text.hasPrefix("1970-01-01T00:00:00"))
    }

    @Test func renderedDatesWorkWithTheDateFilter() async throws {
        let templates = try LiquidVaporTemplates([.init("page", "{{ value | date: '%Y-%m-%d %H:%M' }}")])
        let view = try await LiquidVaporRenderer(templates: templates)
            .render("page", Box(value: Date(timeIntervalSince1970: 86_400 + 3_660)))
        #expect(String(decoding: view.data, as: UTF8.self) == "1970-01-02 01:01")
    }

    @Test func dataDefaultsToBase64() throws {
        let encoded = try LiquidVaporContextEncoder().encode(Box(value: Data("hi".utf8)))
        #expect(encoded["value"] == .string("aGk="))
    }

    @Test func optionsAreForwarded() throws {
        let options = JSONCodingOptions(dateStrategy: .secondsSince1970)
        let encoded = try LiquidVaporContextEncoder(options: options).encode(Box(value: Date(timeIntervalSince1970: 60)))
        #expect(encoded["value"] == .integer(60) || encoded["value"] == .number(60))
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

    @Test func modelErrorsPassThrough() {
        struct Sentinel: Error, Equatable {}
        struct Throwing: Encodable { func encode(to encoder: any Encoder) throws { throw Sentinel() } }
        #expect(throws: Sentinel()) { try LiquidVaporContextEncoder().encode(Throwing()) }
    }

    @Test func limitsComeFromTheCodingOptions() {
        var limits = JSONLimits.balanced
        limits[.stringBytes] = 3
        let encoder = LiquidVaporContextEncoder(options: .init(limits: limits))
        #expect(throws: LiquidJSONError.self) { try encoder.encode(Box(value: "long")) }
    }

    @Test func cancelledConversion() async {
        let task = Task {
            withUnsafeCurrentTask { $0?.cancel() }
            return try LiquidVaporContextEncoder().encode(Box(value: 1))
        }
        await #expect(throws: CancellationError.self) { try await task.value }
    }
}
