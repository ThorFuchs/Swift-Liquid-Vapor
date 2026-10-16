// swift-tools-version: 6.4
import PackageDescription
let package = Package(
    name: "LiquidVaporGraphProbe-vapor-only",
    platforms: [.macOS("26.2")],
    products: [.library(name: "Probe", targets: ["Probe"])],
    dependencies: [
        .package(url: "https://github.com/vapor/vapor.git", revision: "88754c79b3bb298e2ff2765b092691aae8c757b1")
    ],
    targets: [.target(name: "Probe", dependencies: [
            .product(name: "Vapor", package: "vapor")
    ])],
    swiftLanguageModes: [.v6]
)
