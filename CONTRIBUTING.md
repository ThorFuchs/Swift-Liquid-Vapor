# Contributing to Swift-Liquid-Vapor

Please begin with `AGENTS.md` and `Documentation/Architecture/CONSTITUTION.md`. The supported scope is the Vapor 5 `ViewRenderer` adapter; do not expand the Liquid language or depend on alternate template engines.

Use focused patches with strict Swift6 concurrency, native SwiftPM debug/release tests, source pin evidence, adversarial model/source tests and explicit semantics for failures. Any change in escaping, model conversion, resource boundaries or template source identity requires an ADR and a qualification test. Do not add network/file loaders or automatic request-data access without a separate approved gate.

Release tagging and CI platform claims must match the exact tested compiler, Vapor and Swift-Liquid versions. No broad compatibility assurances from shim tests.
