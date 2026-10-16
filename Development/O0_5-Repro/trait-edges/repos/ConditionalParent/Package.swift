// swift-tools-version: 6.4
import PackageDescription
let package = Package(name: "ConditionalParent", products: [.library(name: "ConditionalParent", targets: ["ConditionalParent"])],
    traits: [.trait(name: "Enable"), .default(enabledTraits: [])],
    dependencies: [.package(url: "file:///Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/O0_5-2026-10-16/trait-edges/repos/EmptyDefaultLeaf", from: "1.0.0", traits: [.trait(name: "Extra", condition: .when(traits: ["Enable"]))])],
    targets: [.target(name: "ConditionalParent", dependencies: [.product(name: "EmptyDefaultLeaf", package: "EmptyDefaultLeaf")])], swiftLanguageModes: [.v6])
