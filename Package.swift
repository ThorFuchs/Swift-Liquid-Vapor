// swift-tools-version: 6.4
// SPDX-License-Identifier: Apache-2.0
import PackageDescription

let package = Package(
    name: "Swift-Liquid-Vapor",
    // Vapor 5 requires macOS 27; Linux is the primary platform.
    platforms: [.macOS(.v27)],
    products: [
        .library(name: "LiquidVapor", targets: ["LiquidVapor"])
    ],
    dependencies: [
        .package(url: "https://github.com/ThorFuchs/Swift-Liquid.git", from: "3.0.0"),
        // The adapter needs none of Vapor's optional traits. Applications keep
        // Vapor's default traits through their own Vapor dependency.
        .package(url: "https://github.com/vapor/vapor.git", from: "5.0.0-beta.6", traits: [])
    ],
    targets: [
        .target(name: "LiquidVapor", dependencies: [
            .product(name: "Liquid", package: "Swift-Liquid"),
            .product(name: "Vapor", package: "vapor")
        ]),
        .testTarget(name: "LiquidVaporTests", dependencies: [
            "LiquidVapor",
            .product(name: "Liquid", package: "Swift-Liquid"),
            .product(name: "Vapor", package: "vapor"),
            .product(name: "VaporTesting", package: "vapor")
        ], resources: [.copy("Fixtures")])
    ],
    swiftLanguageModes: [.v6]
)
