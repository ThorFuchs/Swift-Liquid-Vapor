# Direct SDK link-metadata control

This original one-line program isolates native compiler/linker metadata from
SwiftPM and either upstream. Compile it with the exact swiftc, -sdk, -target and
private -module-cache-path command recorded in
Evidence/R1-2026-10-16/sdk-link-direct-control.json, then inspect otool -l.

The selected SDK settings/xcrun report 27.2, the direct control load command reports
SDK 27.0, and the package test executable reports SDK 26.2. All target a 26.2 minimum.
These observations do not establish an SDK validation defect or older-runtime
success. No installed SDK or toolchain is modified. The control was compiled,
not run as a server or renderer.
