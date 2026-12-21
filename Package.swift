// swift-tools-version: 6.4
// SPDX-License-Identifier: Apache-2.0
import PackageDescription

// Vapor 4 line (1.x). The Vapor 5 line (2.x) lives on `main`.
let package = Package(
    name: "Swift-Liquid-Vapor",
    // Swift-Liquid and Vapor 4 run on macOS 15; Linux is the primary platform.
    platforms: [.macOS(.v15)],
    products: [
        .library(name: "LiquidVapor", targets: ["LiquidVapor"])
    ],
    dependencies: [
        .package(url: "https://github.com/ThorFuchs/Swift-Liquid.git", from: "4.0.2"),
        // Named directly because the public API exposes Swift-JSON's coding options.
        // Both majors work (CI tests 2.x and 1.14.0); Swift-Liquid 4.0.2 admits both.
        .package(url: "https://github.com/ThorFuchs/Swift-JSON.git", "1.14.0"..<"3.0.0"),
        .package(url: "https://github.com/vapor/vapor.git", from: "4.122.4")
    ],
    targets: [
        .target(name: "LiquidVapor", dependencies: [
            .product(name: "Liquid", package: "Swift-Liquid"),
            .product(name: "JSON", package: "Swift-JSON"),
            .product(name: "Vapor", package: "vapor")
        ]),
        .testTarget(name: "LiquidVaporTests", dependencies: [
            "LiquidVapor",
            .product(name: "Liquid", package: "Swift-Liquid"),
            .product(name: "JSON", package: "Swift-JSON"),
            .product(name: "Vapor", package: "vapor"),
            .product(name: "VaporTesting", package: "vapor")
        ], resources: [.copy("Fixtures")])
    ],
    swiftLanguageModes: [.v6]
)
