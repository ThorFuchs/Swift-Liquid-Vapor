// swift-tools-version: 6.4
// SPDX-License-Identifier: Apache-2.0
import PackageDescription

let package = Package(
    name: "RichConsumer",
    platforms: [.macOS("26.2")],
    dependencies: [
        .package(name: "Swift-Liquid-Vapor", path: "../.."),
        .package(url: "https://github.com/ThorFuchs/Swift-Liquid.git",
                 revision: "902ecadadf9bca20adc5b496ddec47f058e016a3")
    ],
    targets: [
        .executableTarget(name: "RichConsumer", dependencies: [
            .product(name: "LiquidVapor", package: "Swift-Liquid-Vapor"),
            .product(name: "Liquid", package: "Swift-Liquid")
        ])
    ], swiftLanguageModes: [.v6]
)
