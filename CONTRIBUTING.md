# Contributing to Swift-Liquid-Vapor

Please begin with `AGENTS.md` and `Documentation/Architecture/CONSTITUTION.md`. The supported scope is the Vapor 5 `ViewRenderer` adapter; do not expand the Liquid language or depend on alternate template engines.

Use focused patches with strict Swift6 concurrency, native SwiftPM debug/release tests, source pin evidence, adversarial model/source tests and explicit semantics for failures. Any change in escaping, model conversion, resource boundaries or template source identity requires an ADR and a qualification test. Do not add network/file loaders or automatic request-data access without a separate approved gate.

Release tagging and CI platform claims must match the exact tested compiler, Vapor and Swift-Liquid versions. No broad compatibility assurances from shim tests.

R2 contribution review proposal: identify original authorship, third-party source
and any pre-existing obligations in each contribution; preserve SPDX/attribution
and list copied/adapted material explicitly. Do not import upstream implementation
into this adapter. The current Apache-2.0 proposal and initial copyright attribution
remain subject to owner approval; this document creates no new CLA, DCO, ownership
transfer or license change. Any contribution agreement needs separate maintainer
review. Follow the [distribution/notice ledger](Documentation/Qualification/R2/LEGAL_AND_RELEASE_DECISION.md).

Persistent self-hosted CI accepts reviewed protected-main code only. Contributors
must not be asked to run arbitrary PR code there. Hosted/ephemeral PR checks need
a separately reviewed isolation design. Workflow/action/toolchain updates require
explicit provenance and native evidence, including failed attempts. See the
[CI trust review](Documentation/Qualification/R2/CI_TRUST_REVIEW.md).
