// swift-tools-version: 6.4
import PackageDescription
let package = Package(name: "EmptyDefaultLeaf", products: [.library(name: "EmptyDefaultLeaf", targets: ["EmptyDefaultLeaf"])],
    traits: [.trait(name: "Extra"), .default(enabledTraits: [])],
    dependencies: [],
    targets: [.target(name: "EmptyDefaultLeaf", dependencies: [])], swiftLanguageModes: [.v6])
