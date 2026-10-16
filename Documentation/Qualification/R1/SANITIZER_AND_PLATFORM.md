# Full-package sanitizers and platform — 2026-10-16

- **address: PASS**. Exit 0; tests {'tests': 62, 'suites': 12}; instrumentation receipt `full-address-instrumentation.json`.
- **thread: BLOCKED**. Exit 1; tests None; instrumentation receipt `None`.

Full TSan did not execute tests: Swift Collections 1.6.0's RigidDeque deinit is
rejected under thread instrumentation. The independent one-pin normal Debug
control passes and TSan repeats the same diagnostic. See TSAN_BLOCKER.md and the
raw control logs. This is a compile blocker, not a runtime race report or pass.

Each attempted lane uses actual SwiftPM --sanitize with the same final source and
generated lock, four build jobs, strict Swift concurrency and root warnings as
errors. The full suite retains its 17-operation HTTP barrier and original concurrent
fixtures. No concurrency reduction or blanket sanitizer suppression was applied.
Actual adapter, Liquid engine, Vapor Application and test-executable runtime marker
audits accompany successful instrumentation claims. Raw reports and exits are kept.

Preflight archives completed owned output hashes before cleanup, uses one GiB safety
reserve plus three times the largest measured native configuration as launch
headroom, and continuously enforces that reserve. The original measured native
output footprint is recorded separately from the estimate; this is a local launch
policy, not a universal sanitizer disk requirement. Shared caches, unrelated jobs,
installed toolchains and upstream source were not purged or edited.

macOS 26.2 runtime: **NOT_EXECUTED**. Available execution host is macOS 27.0
26A5416b arm64 with Xcode 27.2 beta SDK/compiler. No configured 26.2 host/VM or VM
controller was found. Compiler deployment target 26.2 does not prove runtime
behavior there. Linux and other Apple runtime platforms are NOT_EXECUTED.

Historical unchanged-core 39/39 ASan/TSan receipts remain in the original O0.5
return; they are distinct from these R1 whole-package executions. Controlled RSS
and logical quota findings are in MEMORY_RETENTION.md and isolated-memory logs.
