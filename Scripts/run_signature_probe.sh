#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="${TMPDIR:-/tmp}/liquidvapor-signature-probe-$$"
trap 'rm -rf "$DEST"' EXIT
mkdir -p "$DEST/Sources/Liquid" "$DEST/Sources/Vapor" "$DEST/Sources/LiquidVapor" "$DEST/Tests/ProbeTests"
cp "$ROOT/Development/SignatureProbe/Liquid.swift" "$DEST/Sources/Liquid/Liquid.swift"
cp "$ROOT/Development/SignatureProbe/Vapor.swift" "$DEST/Sources/Vapor/Vapor.swift"
cp "$ROOT"/Sources/LiquidVapor/*.swift "$DEST/Sources/LiquidVapor/"
cp "$ROOT/Tests/LiquidVaporTests/ContextEncodingTests.swift" "$DEST/Tests/ProbeTests/"
cp "$ROOT/Tests/LiquidVaporTests/TemplatesTests.swift" "$DEST/Tests/ProbeTests/"
cat > "$DEST/Package.swift" <<'SWIFT'
// swift-tools-version: 6.2
import PackageDescription
let package = Package(name:"LiquidVaporSignatureProbe",targets:[
 .target(name:"Liquid"), .target(name:"Vapor"),
 .target(name:"LiquidVapor",dependencies:["Liquid","Vapor"]),
 .testTarget(name:"ProbeTests",dependencies:["LiquidVapor","Liquid","Vapor"])
],swiftLanguageModes:[.v6])
SWIFT
swift --version
swift test -c debug --package-path "$DEST"
