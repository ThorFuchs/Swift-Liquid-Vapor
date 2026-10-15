# Codex O0/O1 return packet

Require a self-contained dated ZIP:

```text
Swift-Liquid-Vapor-O0O1-Return-YYYY-MM-DD/
  STATUS.md
  GATE_RETURN.md
  SOURCE_AND_LOCK.json
  TOOLCHAIN_AND_COMMANDS.txt
  API_AND_DEPENDENCIES.md
  TEST_MATRIX_RESULTS.md
  SEMANTIC_RISKS.md
  SECURITY_AND_RESOURCE_NOTES.md
  UPSTREAM_API_PROPOSALS.md
  NOTICE_AUDIT.md
  NEXT_WAVE.md
  source.patch
  logs/
```

Every factual status claim must cite an executed tool/command, exact pinned revision, date/environment and result. Distinguish partial implementation, pass, fail, unsupported and deferred. Show incremental source diff vs original bootstrap, branch/merge state, public API surface, and any exact release/pin deviations.

Specifically report whether the native Vapor5 `ViewRenderer`, application initializer, `VaporTesting.withApp`, `LiquidEngine.render`, `LiquidVaporContextEncoder`, template alias and resource tests passed. The original control tower verified only Swift 6.2.1 shim-based semantics and source parsing, not the upstream compilation.

Do not auto-merge into `main`, publish a Swift package, change Swift-Liquid, or promise a production release until the gates pass and the maintainer authorizes it.
