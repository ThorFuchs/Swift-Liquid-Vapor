// swift-tools-version: 6.4
// SPDX-License-Identifier: Apache-2.0
import PackageDescription

let package = Package(
    name: "CollectionsTSanRepro", platforms: [.macOS("26.2")],
    products: [.library(name: "Probe", targets: ["Probe"])],
    dependencies: [
        .package(url: "https://github.com/apple/swift-collections.git",
                 revision: "a0cb0954ecb21e4e31b0070e6ed5674e8556685a",
                 traits: ["UnstableContainersPreview"]),
    ],
    targets: [.target(name: "Probe", dependencies: [.product(name: "DequeModule", package: "swift-collections")])],
    swiftLanguageModes: [.v6]
)
