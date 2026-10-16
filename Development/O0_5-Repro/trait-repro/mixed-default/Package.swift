// swift-tools-version: 6.4
import PackageDescription
let package = Package(name: "TraitRepro", dependencies: [.package(url: "file:///Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/O0_5-2026-10-16/trait-repro/repos/ExtraParent", exact: "1.0.0"),
.package(url: "file:///Users/thorfuchs/Projects/Swift-Liquid-Vapor/.build/O0_5-2026-10-16/trait-repro/repos/DefaultParent", exact: "1.0.0")], targets: [.target(name: "Probe", dependencies: [.product(name: "ExtraParent", package: "ExtraParent"), .product(name: "DefaultParent", package: "DefaultParent")])], swiftLanguageModes: [.v6])
