// swift-tools-version: 6.4
import PackageDescription
let package = Package(
    name: "LiquidVaporGraphProbe-liquid-only",
    platforms: [.macOS("26.2")],
    products: [.library(name: "Probe", targets: ["Probe"])],
    dependencies: [
        .package(url: "https://github.com/ThorFuchs/Swift-Liquid.git", revision: "fb81cf4ff01f1bf098ceb5fff65638b1271294e0")
    ],
    targets: [.target(name: "Probe", dependencies: [
            .product(name: "Liquid", package: "Swift-Liquid")
    ])],
    swiftLanguageModes: [.v6]
)
