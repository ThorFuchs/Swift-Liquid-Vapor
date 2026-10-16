# Swift 6.4 CI runner policy

The workflow requires an operator-provisioned self-hosted macOS ARM64 runner labeled
`swift-6.4`, with reviewed `R1_XCODE_DEVELOPER_DIR` and `R1_SWIFT_TOOLCHAIN` runner
variables. It calls `Scripts/ci_r1.py`, never a generic PATH-selected SwiftPM.
Missing directories, conflicting compiler/library overrides or an unreviewed
package-manager binary fail closed. It checks the source manifest, a cold normal
resolver-generated lock, native Debug/Release tests and strict concurrency/warnings.
No hosted image or preview runner label is claimed provisioned or verified.

CI has not been executed remotely in this wave. Configure the runner with a consistent selected Xcode/compiler/SDK and review its logs before claiming a green CI badge. On the native qualification Mac, Xcode 27.2 compiler/SDK paths and the SwiftPM release package manager plus real Xcode manifest-library override are selected per command; see O0_5/TOOLCHAIN_SELECTION.md. Merely selecting Xcode did not unblock its bundled SwiftPM. The accepted O0.5 local native builds and 57-test Debug/Release suites pass, but this is not a remote CI run. The declared deployment floor remains macOS 26.2; the executed host is macOS 27.0. Linux needs a separate native lane.

R1's fresh local cache provenance, generated-lock equality and actual commands are
in `R1/CI_GRAPH_RESOLUTION.md` and Evidence/R1-2026-10-16. The workflow update itself
does not authorize remote settings changes, a push, CI dispatch or publication.
