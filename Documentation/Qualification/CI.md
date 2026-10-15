# Swift 6.4 CI runner policy

The GitHub Actions workflow in `.github/workflows/ci.yml` uses the public-preview `xcode-27` arm64 runner label, documented by GitHub at <https://github.com/actions/runner-images/issues/14404> and <https://github.blog/changelog/2026-07-16-xcode-27-runner-image-now-in-public-preview/>. It is selected because Swift-Liquid and Vapor 5 require Swift 6.4, while the default `macos-26` runner may expose an older Xcode toolchain.

**Do not consider the workflow proven green:** it has not been executed in this control-tower container, and its runner/platform availability may change. Codex must confirm toolchain, deployment target, Package.resolved pins and the exact workflow before enabling a release badge. Add a Linux job only after qualifying the Swift 6.4 Linux toolchain and Vapor 5 dependency compatibility.
