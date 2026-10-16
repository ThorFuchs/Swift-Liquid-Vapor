// swift-tools-version: 6.4
import PackageDescription
let package = Package(name: "TraitLeaf", products: [.library(name: "TraitLeaf", targets: ["TraitLeaf"])],
    traits: [.trait(name: "Base"), .trait(name: "Extra"), .default(enabledTraits: ["Base"])],
    dependencies: [],
    targets: [.target(name: "TraitLeaf", dependencies: [])], swiftLanguageModes: [.v6])
