// SPDX-License-Identifier: Apache-2.0
import Foundation
import Liquid

/// Bounded conversion of a *trusted* application Encodable model into Liquid's
/// typed context. Never converts through JSONSerialization, AnyCodable or JSON
/// numbers; intentionally rejects integers outside Int and nonfinite doubles.
/// Arbitrary custom Encodable code runs on the caller's executor; this is not a
/// sandbox for hostile Codable implementations.
public struct LiquidVaporContextEncoder: Sendable {
    public struct Limits: Sendable, Equatable {
        public var maxNodes: Int
        public var maxDepth: Int
        public var maxUTF8Bytes: Int
        public init(maxNodes: Int = 100_000, maxDepth: Int = 64, maxUTF8Bytes: Int = 8_388_608) {
            self.maxNodes = maxNodes
            self.maxDepth = maxDepth
            self.maxUTF8Bytes = maxUTF8Bytes
        }
    }

    public let limits: Limits
    public init(limits: Limits = .init()) { self.limits = limits }

    public func encode<T: Encodable>(_ value: T) throws -> LiquidObject {
        guard limits.maxNodes > 0, limits.maxDepth > 0, limits.maxUTF8Bytes > 0 else {
            throw LiquidVaporError.invalidEncodingConfiguration
        }
        try Task.checkCancellation()
        let state = _LiquidEncodingState(limits: limits)
        let root = _LiquidBox()
        let encoder = _LiquidEncoder(node: root, state: state, codingPath: [])
        try encoder.encode(value)
        try Task.checkCancellation()
        if let failure = state.failure { throw failure }
        guard case .object = root.kind else { throw LiquidVaporError.modelNotKeyed }
        guard case .object(let result) = try root.finish(state: state, depth: 1) else {
            throw LiquidVaporError.modelNotKeyed
        }
        return result
    }
}

// The following references are strictly invocation-local. They are intentionally
// not Sendable and are never retained in a completed LiquidObject.
private struct _LiquidEntry {
    let name: String
    let value: _LiquidBox
}

private final class _LiquidBox {
    enum Kind {
        case unset
        case value(LiquidValue)
        case object([_LiquidEntry])
        case array([_LiquidBox])
    }

    var kind: Kind = .unset

    func prepareObject(state: _LiquidEncodingState) {
        if case .unset = kind { kind = .object([]) }
        else if case .object = kind {} else {
            state.record(.invalidContainer("conflicting keyed container"))
        }
    }

    func prepareArray(state: _LiquidEncodingState) {
        if case .unset = kind { kind = .array([]) }
        else if case .array = kind {} else {
            state.record(.invalidContainer("conflicting unkeyed container"))
        }
    }

    func put(key: String, value: _LiquidBox, state: _LiquidEncodingState) throws {
        guard case .object(var pairs) = kind else {
            throw LiquidVaporError.invalidContainer("attempt to append keyed entry to non-object")
        }
        guard !pairs.contains(where: { $0.name.utf8.elementsEqual(key.utf8) }) else {
            throw LiquidVaporError.duplicateModelKey(key)
        }
        try state.chargeString(key)
        pairs.append(.init(name: key, value: value))
        kind = .object(pairs)
    }

    func append(_ value: _LiquidBox) throws {
        guard case .array(var elements) = kind else {
            throw LiquidVaporError.invalidContainer("attempt to append array item to non-array")
        }
        elements.append(value)
        kind = .array(elements)
    }

    func finish(state: _LiquidEncodingState, depth: Int) throws -> LiquidValue {
        try Task.checkCancellation()
        guard depth <= state.limits.maxDepth else { throw LiquidVaporError.modelDepthExceeded }
        switch kind {
        case .unset:
            throw LiquidVaporError.modelEncodedNothing("(no Encodable value)")
        case .value(let value):
            return value
        case .array(let elements):
            var built: [LiquidValue] = []
            built.reserveCapacity(elements.count)
            for element in elements { built.append(try element.finish(state: state, depth: depth + 1)) }
            return .array(built)
        case .object(let entries):
            var built: [LiquidObject.Entry] = []
            built.reserveCapacity(entries.count)
            for entry in entries {
                let value = try entry.value.finish(state: state, depth: depth + 1)
                built.append(.init(entry.name, value))
            }
            return .object(LiquidObject(built))
        }
    }
}

private final class _LiquidEncodingState {
    let limits: LiquidVaporContextEncoder.Limits
    var nodes = 0
    var bytes = 0
    var failure: LiquidVaporError?

    init(limits: LiquidVaporContextEncoder.Limits) { self.limits = limits }

    func record(_ error: LiquidVaporError) {
        if failure == nil { failure = error }
    }

    func chargeNode(depth: Int) throws {
        try Task.checkCancellation()
        guard depth <= limits.maxDepth else { throw LiquidVaporError.modelDepthExceeded }
        guard nodes < limits.maxNodes else { throw LiquidVaporError.modelValueCapacityExceeded }
        nodes += 1
    }

    func chargeString(_ string: String) throws {
        let n = string.utf8.count
        guard n <= limits.maxUTF8Bytes - bytes else {
            throw LiquidVaporError.modelStringCapacityExceeded
        }
        bytes += n
    }
}

private struct _LiquidEncoder: Encoder {
    let node: _LiquidBox
    let state: _LiquidEncodingState
    let codingPath: [any CodingKey]
    var userInfo: [CodingUserInfoKey: Any] { [:] }

    func container<Key: CodingKey>(keyedBy type: Key.Type) -> KeyedEncodingContainer<Key> {
        node.prepareObject(state: state)
        return KeyedEncodingContainer(_LiquidKeyed<Key>(node: node, state: state, codingPath: codingPath))
    }

    func unkeyedContainer() -> any UnkeyedEncodingContainer {
        node.prepareArray(state: state)
        return _LiquidUnkeyed(node: node, state: state, codingPath: codingPath)
    }

    func singleValueContainer() -> any SingleValueEncodingContainer {
        _LiquidSingle(node: node, state: state, codingPath: codingPath)
    }

    func encode<T: Encodable>(_ value: T) throws {
        try state.chargeNode(depth: codingPath.count + 1)
        try Task.checkCancellation()
        // Avoid Swift's NSNumber/Bool bridging, preserve explicit scalar types.
        let at = codingPath.map(\.stringValue).joined(separator: ".")
        switch value {
        case let value as Bool:
            node.kind = .value(.bool(value))
        case let value as String:
            try state.chargeString(value)
            node.kind = .value(.string(value))
        case let value as Int:
            node.kind = .value(.integer(value))
        case let value as Int8:
            node.kind = .value(.integer(Int(value)))
        case let value as Int16:
            node.kind = .value(.integer(Int(value)))
        case let value as Int32:
            node.kind = .value(.integer(Int(value)))
        case let value as Int64:
            guard let exact = Int(exactly: value) else { throw LiquidVaporError.modelNumberOutOfRange(at) }
            node.kind = .value(.integer(exact))
        case let value as UInt:
            guard let exact = Int(exactly: value) else { throw LiquidVaporError.modelNumberOutOfRange(at) }
            node.kind = .value(.integer(exact))
        case let value as UInt8:
            node.kind = .value(.integer(Int(value)))
        case let value as UInt16:
            node.kind = .value(.integer(Int(value)))
        case let value as UInt32:
            guard let exact = Int(exactly: value) else { throw LiquidVaporError.modelNumberOutOfRange(at) }
            node.kind = .value(.integer(exact))
        case let value as UInt64:
            guard let exact = Int(exactly: value) else { throw LiquidVaporError.modelNumberOutOfRange(at) }
            node.kind = .value(.integer(exact))
        case let value as Float:
            guard value.isFinite else { throw LiquidVaporError.nonfiniteModelNumber(at) }
            node.kind = .value(.number(Double(value)))
        case let value as Double:
            guard value.isFinite else { throw LiquidVaporError.nonfiniteModelNumber(at) }
            node.kind = .value(.number(value))
        case is Date:
            throw LiquidVaporError.unsupportedModelType("Date requires an explicit application strategy")
        case is Data:
            throw LiquidVaporError.unsupportedModelType("Data requires an explicit application strategy")
        case is Decimal:
            throw LiquidVaporError.unsupportedModelType("Decimal is not a Liquid exact-decimal value")
        default:
            try value.encode(to: self)
            if case .unset = node.kind { throw LiquidVaporError.modelEncodedNothing(at) }
        }
    }
}

private struct _LiquidKeyed<Key: CodingKey>: KeyedEncodingContainerProtocol {
    let node: _LiquidBox
    let state: _LiquidEncodingState
    let codingPath: [any CodingKey]

    mutating func encodeNil(forKey key: Key) throws {
        let child = try insert(forKey: key)
        try _LiquidEncoder(node: child, state: state, codingPath: codingPath + [key]).encodeNil()
    }

    mutating func encode<T: Encodable>(_ value: T, forKey key: Key) throws {
        let child = try insert(forKey: key)
        try _LiquidEncoder(node: child, state: state, codingPath: codingPath + [key]).encode(value)
    }

    func nestedContainer<NestedKey: CodingKey>(keyedBy keyType: NestedKey.Type, forKey key: Key) -> KeyedEncodingContainer<NestedKey> {
        let child = nonthrowingInsert(key: key)
        return _LiquidEncoder(node: child, state: state, codingPath: codingPath + [key]).container(keyedBy: keyType)
    }

    func nestedUnkeyedContainer(forKey key: Key) -> any UnkeyedEncodingContainer {
        let child = nonthrowingInsert(key: key)
        return _LiquidEncoder(node: child, state: state, codingPath: codingPath + [key]).unkeyedContainer()
    }

    func superEncoder() -> any Encoder {
        let key = _LiquidKey(stringValue: "super", intValue: nil)
        let child = nonthrowingInsert(key: key)
        return _LiquidEncoder(node: child, state: state, codingPath: codingPath + [key])
    }

    func superEncoder(forKey key: Key) -> any Encoder {
        let child = nonthrowingInsert(key: key)
        return _LiquidEncoder(node: child, state: state, codingPath: codingPath + [key])
    }

    private func insert(forKey key: Key) throws -> _LiquidBox {
        try state.chargeNode(depth: codingPath.count + 2)
        let child = _LiquidBox()
        try node.put(key: key.stringValue, value: child, state: state)
        return child
    }

    private func nonthrowingInsert(key: any CodingKey) -> _LiquidBox {
        let child = _LiquidBox()
        do {
            try state.chargeNode(depth: codingPath.count + 2)
            try node.put(key: key.stringValue, value: child, state: state)
        } catch let issue as LiquidVaporError { state.record(issue) }
        catch { state.record(.invalidContainer("nested-key admission failed")) }
        return child
    }
}

private struct _LiquidUnkeyed: UnkeyedEncodingContainer {
    let node: _LiquidBox
    let state: _LiquidEncodingState
    let codingPath: [any CodingKey]

    var count: Int {
        if case .array(let values) = node.kind { values.count } else { 0 }
    }

    mutating func encodeNil() throws {
        let child = try append()
        let index = _LiquidKey(stringValue: "Index \(count - 1)", intValue: count - 1)
        try _LiquidEncoder(node: child, state: state, codingPath: codingPath + [index]).encodeNil()
    }

    mutating func encode<T: Encodable>(_ value: T) throws {
        let child = try append()
        let index = _LiquidKey(stringValue: "Index \(count - 1)", intValue: count - 1)
        try _LiquidEncoder(node: child, state: state, codingPath: codingPath + [index]).encode(value)
    }

    mutating func nestedContainer<NestedKey: CodingKey>(keyedBy keyType: NestedKey.Type) -> KeyedEncodingContainer<NestedKey> {
        let child = nonthrowingAppend()
        let index = _LiquidKey(stringValue: "Index \(max(0, count - 1))", intValue: max(0, count - 1))
        return _LiquidEncoder(node: child, state: state, codingPath: codingPath + [index]).container(keyedBy: keyType)
    }

    mutating func nestedUnkeyedContainer() -> any UnkeyedEncodingContainer {
        let child = nonthrowingAppend()
        let index = _LiquidKey(stringValue: "Index \(max(0, count - 1))", intValue: max(0, count - 1))
        return _LiquidEncoder(node: child, state: state, codingPath: codingPath + [index]).unkeyedContainer()
    }

    mutating func superEncoder() -> any Encoder {
        let child = nonthrowingAppend()
        let index = _LiquidKey(stringValue: "Index \(max(0, count - 1))", intValue: max(0, count - 1))
        return _LiquidEncoder(node: child, state: state, codingPath: codingPath + [index])
    }

    private func append() throws -> _LiquidBox {
        // Value node itself is counted by the nested encoder; structural-only
        // containers are charged in the nonthrowing paths below.
        let child = _LiquidBox()
        try node.append(child)
        return child
    }

    private func nonthrowingAppend() -> _LiquidBox {
        let child = _LiquidBox()
        do {
            try state.chargeNode(depth: codingPath.count + 2)
            try node.append(child)
        } catch let e as LiquidVaporError { state.record(e) }
        catch { state.record(.invalidContainer("nested-array admission failed")) }
        return child
    }
}

private struct _LiquidSingle: SingleValueEncodingContainer {
    let node: _LiquidBox
    let state: _LiquidEncodingState
    let codingPath: [any CodingKey]

    mutating func encodeNil() throws {
        try state.chargeNode(depth: codingPath.count + 1)
        guard case .unset = node.kind else { throw LiquidVaporError.invalidContainer("single value already written") }
        node.kind = .value(.null)
    }

    mutating func encode<T: Encodable>(_ value: T) throws {
        guard case .unset = node.kind else { throw LiquidVaporError.invalidContainer("single value already written") }
        try _LiquidEncoder(node: node, state: state, codingPath: codingPath).encode(value)
    }
}

private struct _LiquidKey: CodingKey {
    let stringValue: String
    let intValue: Int?
    init(stringValue: String, intValue: Int?) { self.stringValue = stringValue; self.intValue = intValue }
    init?(stringValue: String) { self.init(stringValue: stringValue, intValue: nil) }
    init?(intValue: Int) { self.init(stringValue: "Index \(intValue)", intValue: intValue) }
}

private extension _LiquidEncoder {
    func encodeNil() throws {
        var single = singleValueContainer()
        try single.encodeNil()
    }
}
