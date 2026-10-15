import Foundation
public struct Request:Sendable {public init() {}}
public struct View:Sendable { public var data:Data; public init(data:Data){self.data=data}}
public protocol ViewRenderer:Sendable {
 func `for`(_ request: Request)->any ViewRenderer
 func render(_ name:String,_ context:some Encodable) async throws -> View
}
