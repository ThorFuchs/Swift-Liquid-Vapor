// swift-tools-version: 6.4
import PackageDescription
let package = Package(name: "CollectionsGraphProbe", platforms: [.macOS("26.2")],
 dependencies: [
  .package(url: "https://github.com/apple/swift-collections.git", exact: "1.6.0", traits: ["UnstableContainersPreview"]),
  .package(url: "https://github.com/apple/swift-async-algorithms.git", exact: "1.1.5", traits: ["UnstableAsyncStreaming"])
 ], targets: [.target(name: "GraphProbe", dependencies: [
  .product(name: "OrderedCollections", package: "swift-collections"),
  .product(name: "AsyncAlgorithms", package: "swift-async-algorithms")
 ])], swiftLanguageModes: [.v6])
