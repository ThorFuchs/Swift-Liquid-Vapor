// swift-tools-version: 6.4
import PackageDescription
let package = Package(name: "EdgeProbe", products: [.library(name: "EdgeProbe", targets: ["EdgeProbe"])],
    
    dependencies: [.package(url: "file:///Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/O0_5-2026-10-16/trait-edges/repos/EmptyDefaultLeaf", from: "1.0.0", traits: ["Extra"]), .package(url: "file:///Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/O0_5-2026-10-16/trait-edges/repos/ConditionalParent", from: "1.0.0", traits: ["Enable"])],
    targets: [.target(name: "EdgeProbe", dependencies: [.product(name: "EmptyDefaultLeaf", package: "EmptyDefaultLeaf"), .product(name: "ConditionalParent", package: "ConditionalParent")])], swiftLanguageModes: [.v6])
