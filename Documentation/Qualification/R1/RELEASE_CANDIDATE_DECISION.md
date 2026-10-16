# R1 maintainer decision — no publication authorization

The proposed candidate retains accepted c1fea231 behavior and both upstream pins.
Shipping source, public signatures, raw HTML semantics, error propagation and the
caller-provided source boundary are unchanged. R1 adds qualification tooling,
adversarial tests and evidence, with a fail-closed proposed CI workflow.

The next move is to provision an actual supported CI runner and execute the cold
resolve plus native Debug/Release workflow with the reviewed toolchain variables.
The local fresh-source/empty-cache run demonstrates this host's supported selection;
it does not prove a remotely green workflow. No GitHub settings were modified.

Before any public prerelease, the maintainer must choose the documented Unicode
runtime-alias limitation (candidate A) or separately authorize upstream registry
work (candidate B), review the host error/logging policy for disclosure, confirm
copyright/NOTICE and proposed licensing, and assess any explicitly unqualified
sanitizer or platform claims. macOS 26.2 is a declared minimum pending a real
runtime witness. Linux and other platforms remain unqualified.

Full ASan now passes 62/62 tests. Full TSan is blocked during Swift Collections
compilation, with a passing one-pin Debug control and a matching TSan failure.
Review TSAN_BLOCKER.md before authorizing a separate report or toolchain update;
the shipping graph and upstream source remain frozen.

The test-only fixed-envelope middleware is a concrete reviewable recommendation;
the library does not install it. Default host Abort/error/logging disclosure is
not made safe by changing a template name convention or HTML escape behavior.
Exact-runtime identity and a global allocation/RSS bound remain unsupported.

No next feature wave is started. LiquidCodable, loaders, caching, request projection,
streaming, custom tags, upstream edits and dependency upgrades need separate scope.
No merge, push, remote PR, tag, publication or licensing decision is performed.
