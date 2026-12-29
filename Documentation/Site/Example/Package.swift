// swift-tools-version: 6.4
// SPDX-License-Identifier: Apache-2.0
// The server on the website. The site build runs it against the documented release.
import PackageDescription

let package = Package(
    name: "Example",
    platforms: [.macOS(.v27)],
    dependencies: [
        .package(path: "../../.."),
        .package(url: "https://github.com/vapor/vapor.git", from: "5.0.0-beta.7"),
    ],
    targets: [
        .executableTarget(name: "Server", dependencies: [
            .product(name: "LiquidVapor", package: "Swift-Liquid-Vapor"),
            .product(name: "Vapor", package: "vapor"),
        ]),
    ],
    swiftLanguageModes: [.v6]
)
