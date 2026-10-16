// swift-tools-version: 6.4
import PackageDescription
let package = Package(name: "DefaultParent", products: [.library(name: "DefaultParent", targets: ["DefaultParent"])],
    
    dependencies: [.package(url: "file:///Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/O0_5-2026-10-16/trait-repro/repos/TraitLeaf", exact: "1.0.0")],
    targets: [.target(name: "DefaultParent", dependencies: [.product(name: "TraitLeaf", package: "TraitLeaf")])], swiftLanguageModes: [.v6])
