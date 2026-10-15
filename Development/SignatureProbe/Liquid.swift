public indirect enum LiquidValue: Sendable, Equatable {
 case null, bool(Bool), integer(Int), number(Double), string(String), array([LiquidValue]), object(LiquidObject)
}
public struct LiquidObject: Sendable, Equatable {
 public struct Entry: Sendable, Equatable {
   public let key:String;public let value:LiquidValue
   public init(_ key:String, _ value:LiquidValue) {self.key=key;self.value=value}
 }
 public var entries:[Entry]; public init(_ entries:[Entry]=[]) {self.entries=entries}
 public subscript(_ key:String) -> LiquidValue? {entries.first{$0.key==key}?.value}
}
public enum LiquidSyntaxMode:Sendable {case lax,strict,strict2}
public struct LiquidLimits:Sendable {public var sourceBytes:Int; public init(sourceBytes:Int=1_048_576){self.sourceBytes=sourceBytes}; public static var `default`:Self {.init()}}
public struct LiquidTemplate:Sendable {public let source:String;public init(_ s:String,syntaxMode:LiquidSyntaxMode = .lax, limits:LiquidLimits = .default) throws {self.source=s}}
public struct LiquidEngine:Sendable {
 public init(strictFilters:Bool = false) {}
 public func render(_ template:LiquidTemplate,context:LiquidObject = .init(),templates:[String:LiquidTemplate]=[:]) async throws -> String { template.source }
}
