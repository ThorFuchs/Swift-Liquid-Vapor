# Swift 6.4 CI runner policy

The workflow requires an operator-provisioned self-hosted macOS ARM64 runner labeled `swift-6.4`. No GitHub-hosted image or preview runner label is claimed available or verified. The workflow checks the compiler version, source manifest, exact dependency graph, native debug/release tests, strict concurrency and formatting.

CI has not been executed remotely in this wave. Configure the runner with a consistent selected Xcode/compiler/SDK and review its logs before claiming a green CI badge. On the native qualification Mac, Xcode 27.2 is selected per command and the inherited `SDKROOT` is cleared. The declared deployment floor remains macOS 26.2; the executed host is macOS 27.0. Linux needs a separate native lane.
