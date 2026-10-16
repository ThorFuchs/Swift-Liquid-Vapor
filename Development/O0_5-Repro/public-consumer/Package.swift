// swift-tools-version: 6.4
import PackageDescription
let package = Package(name: "ExampleConsumer", platforms: [.macOS("26.2")],
 products: [.library(name: "ExampleConsumer", targets: ["ExampleConsumer"])],
 dependencies: [
  .package(path: "/Users/thorfuchs/Projects/Swift-Liquid-Vapor"),
  .package(url: "https://github.com/vapor/vapor.git", revision: "88754c79b3bb298e2ff2765b092691aae8c757b1")
 ], targets: [.target(name: "ExampleConsumer", dependencies: [
  .product(name: "LiquidVapor", package: "Swift-Liquid-Vapor"),
  .product(name: "Vapor", package: "vapor")
 ])], swiftLanguageModes: [.v6])
