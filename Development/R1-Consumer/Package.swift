// swift-tools-version: 6.4
// SPDX-License-Identifier: Apache-2.0
import PackageDescription

let package = Package(
    name: "R1Consumer", platforms: [.macOS("26.2")],
    products: [.library(name: "R1Consumer", targets: ["R1Consumer"])],
    dependencies: [
        .package(path: "../.."),
        .package(url: "https://github.com/vapor/vapor.git", revision: "88754c79b3bb298e2ff2765b092691aae8c757b1"),
    ],
    targets: [
        .target(name: "R1Consumer", dependencies: [
            .product(name: "LiquidVapor", package: "Swift-Liquid-Vapor"), .product(name: "Vapor", package: "vapor"),
        ]),
        .testTarget(name: "R1ConsumerTests", dependencies: [
            "R1Consumer", .product(name: "VaporTesting", package: "vapor"),
        ]),
    ], swiftLanguageModes: [.v6]
)
