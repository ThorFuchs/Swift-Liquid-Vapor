// SPDX-License-Identifier: Apache-2.0
import Foundation
import Liquid
import Testing

@testable import LiquidVapor

@Suite("Encoder adversarial contracts")
struct EncoderAdversarialTests {
    struct Key: CodingKey {
        let stringValue: String
        var intValue: Int? { nil }
        init(_ value: String) { stringValue = value }
        init?(stringValue: String) { self.init(stringValue) }
        init?(intValue: Int) { return nil }
    }
    struct Box<T: Encodable>: Encodable { let value: T }
    enum HostFailure: Error, Equatable { case sentinel }

    @Test func numericEdgesAndOptionals() throws {
        let encoder = LiquidVaporContextEncoder()
        #expect(try encoder.encode(Box(value: Int64.min))["value"] == .integer(Int.min))
        #expect(try encoder.encode(Box(value: UInt64(Int.max)))["value"] == .integer(Int.max))
        #expect(try encoder.encode(Box(value: Float(0.1)))["value"] == .number(Double(Float(0.1))))
        let zero = try encoder.encode(Box(value: -Double.zero))["value"]
        if case .number(let number) = zero { #expect(number.sign == .minus) } else { Issue.record("Lost signed zero") }
        #expect(
            try encoder.encode(Box(value: [1, nil, 3] as [Int?]))["value"] == .array([.integer(1), .null, .integer(3)]))
    }

    @Test func unsupportedAndNonfinite() {
        let encoder = LiquidVaporContextEncoder()
        #expect(throws: LiquidVaporError.unsupportedModelType("Data requires an explicit application strategy")) {
            try encoder.encode(Box(value: Data([0, 255])))
        }
        #expect(throws: LiquidVaporError.unsupportedModelType("Decimal is not a Liquid exact-decimal value")) {
            try encoder.encode(Box(value: Decimal(string: "0.1")!))
        }
        for value in [Double.nan, .infinity, -.infinity] {
            #expect(throws: LiquidVaporError.nonfiniteModelNumber("value")) { try encoder.encode(Box(value: value)) }
        }
        #expect(throws: LiquidVaporError.nonfiniteModelNumber("value")) { try encoder.encode(Box(value: Float.nan)) }
        #expect(throws: LiquidVaporError.modelNotKeyed) { try encoder.encode("scalar") }
    }

    struct Nested: Encodable {
        func encode(to encoder: any Encoder) throws {
            var root = encoder.container(keyedBy: Key.self)
            var child = root.nestedContainer(keyedBy: Key.self, forKey: Key("object"))
            try child.encode("text", forKey: Key("renamed"))
            var array = root.nestedUnkeyedContainer(forKey: Key("array"))
            var object = array.nestedContainer(keyedBy: Key.self)
            try object.encode(true, forKey: Key("flag"))
            var inner = array.nestedUnkeyedContainer()
            try inner.encodeNil()
            try Box(value: 2).encode(to: array.superEncoder())
            try Box(value: 3).encode(to: root.superEncoder())
            try Box(value: 4).encode(to: root.superEncoder(forKey: Key("base")))
        }
    }

    @Test func nestedAndSuperEncoders() throws {
        let result = try LiquidVaporContextEncoder().encode(Nested())
        #expect(result["object"] == .object(["renamed": "text"]))
        #expect(result["array"] == .array([.object(["flag": true]), .array([.null]), .object(["value": 2])]))
        #expect(result["super"] == .object(["value": 3]))
        #expect(result["base"] == .object(["value": 4]))
    }

    struct Broken: Encodable {
        let mode: Int
        func encode(to encoder: any Encoder) throws {
            var root = encoder.container(keyedBy: Key.self)
            try root.encode("kept", forKey: Key("first"))
            switch mode {
            case 0: _ = encoder.unkeyedContainer()
            case 1:
                do { try root.encode("duplicate", forKey: Key("first")) } catch {}
            case 2:
                _ = root.superEncoder(forKey: Key("unfinished"))
            case 3:
                _ = root.nestedContainer(keyedBy: Key.self, forKey: Key("first"))
            default:
                do { try root.encode(Throwing(), forKey: Key("failure")) } catch {}
            }
        }
    }
    struct Throwing: Encodable {
        func encode(to encoder: any Encoder) throws { throw HostFailure.sentinel }
    }

    @Test(arguments: 0...4) func incompleteTreesNeverEscape(mode: Int) {
        #expect(throws: (any Error).self) { try LiquidVaporContextEncoder().encode(Broken(mode: mode)) }
    }

    @Test func hostExceptionPropagates() {
        #expect(throws: HostFailure.sentinel) { try LiquidVaporContextEncoder().encode(Box(value: Throwing())) }
    }

    @Test func inclusiveLocalBudgets() throws {
        // Root, keyed reservation, scalar visit; key (5 bytes) + string (2).
        let value = Box(value: "é")
        #expect(
            try LiquidVaporContextEncoder(limits: .init(maxNodes: 3, maxDepth: 2, maxUTF8Bytes: 7)).encode(value)[
                "value"] == "é")
        #expect(throws: LiquidVaporError.modelStringCapacityExceeded) {
            try LiquidVaporContextEncoder(limits: .init(maxUTF8Bytes: 6)).encode(value)
        }
        #expect(throws: LiquidVaporError.modelValueCapacityExceeded) {
            try LiquidVaporContextEncoder(limits: .init(maxNodes: 2)).encode(value)
        }
        #expect(throws: LiquidVaporError.modelDepthExceeded) {
            try LiquidVaporContextEncoder(limits: .init(maxDepth: 1)).encode(value)
        }
        #expect(throws: LiquidVaporError.modelValueCapacityExceeded) {
            try LiquidVaporContextEncoder(limits: .init(maxNodes: 8)).encode(
                Box(value: Array(repeating: 1, count: 100)))
        }
    }

    @Test func cancelledConversion() async throws {
        let task = Task {
            withUnsafeCurrentTask { $0?.cancel() }
            return try LiquidVaporContextEncoder().encode(Box(value: Array(0..<100)))
        }
        await #expect(throws: CancellationError.self) { try await task.value }
    }

    class Parent: Encodable {
        func encode(to encoder: any Encoder) throws {
            var keyed = encoder.container(keyedBy: Key.self)
            try keyed.encode("parent", forKey: Key("name"))
        }
    }
    final class Child: Parent {
        override func encode(to encoder: any Encoder) throws {
            var keyed = encoder.container(keyedBy: Key.self)
            try keyed.encode("child", forKey: Key("name"))
            try super.encode(to: keyed.superEncoder())
        }
    }
    @Test func actualClassInheritance() throws {
        let result = try LiquidVaporContextEncoder().encode(Child())
        #expect(result["name"] == "child")
        #expect(result["super"] == .object(["name": "parent"]))
    }

    struct Single: Encodable {
        let duplicate: Bool
        func encode(to encoder: any Encoder) throws {
            var single = encoder.singleValueContainer()
            try single.encode(7)
            if duplicate {
                do { try single.encodeNil() } catch {}
            }
        }
    }
    @Test func singleValueAndCaughtOverwrite() throws {
        #expect(try LiquidVaporContextEncoder().encode(Box(value: Single(duplicate: false)))["value"] == 7)
        #expect(throws: (any Error).self) {
            try LiquidVaporContextEncoder().encode(Box(value: Single(duplicate: true)))
        }
    }

    struct Nothing: Encodable { func encode(to encoder: any Encoder) throws {} }
    @Test func emptyObjectDiffersFromUnwrittenValue() throws {
        #expect(try LiquidVaporContextEncoder().encode([String: String]()).entries.isEmpty)
        #expect(throws: LiquidVaporError.modelEncodedNothing("value")) {
            try LiquidVaporContextEncoder().encode(Box(value: Nothing()))
        }
    }

    struct CancellingModel: Encodable {
        func encode(to encoder: any Encoder) throws {
            var keyed = encoder.container(keyedBy: Key.self)
            try keyed.encode("first", forKey: Key("first"))
            withUnsafeCurrentTask { $0?.cancel() }
            _ = keyed.nestedUnkeyedContainer(forKey: Key("later"))
        }
    }
    @Test func cancellationDuringNonthrowingContainerAdmission() async throws {
        let task = Task { try LiquidVaporContextEncoder().encode(CancellingModel()) }
        await #expect(throws: CancellationError.self) { try await task.value }
    }

    @Test func wideIntegersUseExactNativeBounds() throws {
        let encoder = LiquidVaporContextEncoder()
        #expect(try encoder.encode(Box(value: Int128(Int.min)))["value"] == .integer(Int.min))
        #expect(try encoder.encode(Box(value: UInt128(Int.max)))["value"] == .integer(Int.max))
        #expect(throws: LiquidVaporError.modelNumberOutOfRange("value")) {
            try encoder.encode(Box(value: Int128.max))
        }
        #expect(throws: LiquidVaporError.modelNumberOutOfRange("value")) {
            try encoder.encode(Box(value: UInt128.max))
        }
    }

    struct RecursiveSingle: Encodable {
        func encode(to encoder: any Encoder) throws {
            var single = encoder.singleValueContainer()
            try single.encode(self)
        }
    }
    @Test func samePathDelegationIsDepthBounded() {
        #expect(throws: LiquidVaporError.invalidEncodingConfiguration) {
            try LiquidVaporContextEncoder(limits: .init(maxDepth: 129)).encode(Box(value: 1))
        }
        #expect(throws: LiquidVaporError.modelDepthExceeded) {
            try LiquidVaporContextEncoder().encode(Box(value: RecursiveSingle()))
        }
    }
}
