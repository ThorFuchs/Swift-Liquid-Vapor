#!/usr/bin/env python3
"""Prepare original graph-only probes of the selected Collections trait edge."""
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'.build/O0_5-2026-10-16/collections-repro'
for case,traits,collection_traits,suffix in [
    ('conditional-default','["UnstableAsyncStreaming"]','','.git'),
    ('default-control','[]','','.git'),
    ('explicit-equivalent','["UnstableAsyncStreaming"]',', traits: ["UnstableContainersPreview"]','.git'),
    ('url-spelling','["UnstableAsyncStreaming"]','',''),
    ('url-spelling-control','[]','','')]:
    path=OUT/case
    if path.exists():raise SystemExit('Refusing to overwrite '+str(path))
    (path/'Sources/GraphProbe').mkdir(parents=True)
    (path/'Package.swift').write_text(f'''// swift-tools-version: 6.4
import PackageDescription
let package = Package(name: "CollectionsGraphProbe", platforms: [.macOS("26.2")],
 dependencies: [
  .package(url: "https://github.com/apple/swift-collections{suffix}", exact: "1.6.0"{collection_traits}),
  .package(url: "https://github.com/apple/swift-async-algorithms.git", exact: "1.1.5", traits: {traits})
 ], targets: [.target(name: "GraphProbe", dependencies: [
  .product(name: "OrderedCollections", package: "swift-collections"),
  .product(name: "AsyncAlgorithms", package: "swift-async-algorithms")
 ])], swiftLanguageModes: [.v6])
''')
    (path/'Sources/GraphProbe/Marker.swift').write_text('public struct GraphProbeMarker {}\n')
print('Prepared '+str(OUT))
