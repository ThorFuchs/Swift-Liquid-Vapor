// swift-tools-version: 6.4
// SPDX-License-Identifier: Apache-2.0
import PackageDescription

let package = Package(
    name: "LiquidVaporExample",
    platforms: [.macOS(.v27)],
    dependencies: [
        .package(path: "../.."),
        .package(url: "https://github.com/vapor/vapor.git", from: "5.0.0-beta.6"),
    ],
    targets: [
        .executableTarget(name: "LiquidVaporExample", dependencies: [
            .product(name: "LiquidVapor", package: "Swift-Liquid-Vapor"),
            .product(name: "Vapor", package: "vapor"),
        ]),
    ],
    swiftLanguageModes: [.v6]
)
