import Foundation
import Liquid
import LiquidVapor

struct Customer:Encodable {let id:Int;let name:String;let roles:[String];let empty:String?}
struct Large:Encodable {let n:UInt64}
struct Infinity:Encodable {let n:Double}
struct Dup:Encodable {
 enum CodingKeys:String,CodingKey {case x}
 func encode(to encoder:any Encoder) throws {
   var keyed=encoder.container(keyedBy:CodingKeys.self)
   try keyed.encode(1,forKey:.x)
   try keyed.encode(2,forKey:.x)
 }
}
@main struct Entry {
 static func main() throws {
  let value=try LiquidVaporContextEncoder().encode(Customer(id:9,name:"Ada",roles:["dev","ops"],empty:nil))
  precondition(value.entries.count==3,"ordinary model")
  precondition(value["id"] == .integer(9))
  precondition(value["name"] == .string("Ada"))
  precondition(value["roles"] == .array([.string("dev"),.string("ops")]))
  do { _ = try LiquidVaporContextEncoder().encode(Large(n:.max)); preconditionFailure("lost overflow") }
  catch LiquidVaporError.modelNumberOutOfRange { }
  do { _ = try LiquidVaporContextEncoder().encode(Infinity(n:.infinity)); preconditionFailure("lost nonfinite") }
  catch LiquidVaporError.nonfiniteModelNumber { }
  do { _ = try LiquidVaporContextEncoder().encode(Dup()); preconditionFailure("lost duplicate") }
  catch LiquidVaporError.duplicateModelKey { }
  let bundle=try LiquidVaporTemplates([.init("welcome.liquid","Hello")])
  let loaded = try bundle.template(named:"welcome")
  precondition(loaded.source == "Hello")
  print("PASS: custom Codable model, array, optional, overflow, nonfinite, duplicate and template lookup (signature-shim test)")
 }
}
