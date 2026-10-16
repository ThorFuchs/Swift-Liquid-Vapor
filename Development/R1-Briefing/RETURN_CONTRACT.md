# Codex R1 Return — mandatory evidence package

Return a dated immutable ZIP containing the source branch and exact diff from `c1fea23150a9e82ee935db1b64f480be76ebb646`, as well as (or linked to, with integrity proof) the unchanged O0.5 primary evidence.

```
R1-Return-YYYY-MM-DD/
  STATUS.md
  ACCEPTANCE_MATRIX.md
  PINNED_BASELINE.json
  GENERATED_PACKAGE_RESOLVED.json
  TOOLCHAIN_ATTESTATION.json
  CI_GRAPH_RESOLUTION.md
  NAMING_POLICY_DECISION.md
  UNICODE_PARTIAL_PROBES.json
  HTTP_ERROR_REDACTION.md
  SANITIZER_AND_PLATFORM.md
  MEMORY_RETENTION.md
  PUBLIC_API_AND_NOTICE.md
  RELEASE_CANDIDATE_DECISION.md
  SOURCE_DIFF.patch
  source.git.bundle   # or complete tracked source tar.gz + exact commit evidence
  logs/...
  MANIFEST.sha256
```

### STATUS.md and gates

Every R1G0–R1G5 gate must be `PASS | PARTIAL | BLOCKED | NOT_EXECUTED` with source refs and exact commands/process exits. A normal Xcode/SwiftPM noncompletion remains a timed-out command, never a successful resolver result. Do not erase failures or relabel historical core sanitizers as current whole-package tests.

### Conformance and security

Record **case-by-case test counts** (including skipped), status and output hashes, exact Unicode input spellings, bit-for-bit HTTP success/error response bytes where safe, and redacted secret-sentinel evidence. Only expose sanitized fixture names/data; never export real credentials.

### Compilation and clean runner

Record genuine root lock and its originHash, 31 resolved dependency SHAs, SwiftPM release binary checksum, Xcode compiler and SDK exact versions, runner hardware/OS and cache state. Preserve first cold-run resolution and separate repeated warm-run results. No fabricated lock.

### Source/legal

Retain unchanged upstream tags and source notices, public API snapshot, proposed copyright/NOTICE, zero unreviewed dependencies, reproducible SHA-256 manifest and a clear list of files changed. Record branch name, parent commit, remote/push state. Release candidate is *not* an actual published package.

### Escalation

If Codex proposes touching Swift-Liquid to fix scalar-exact partial names, or changing Vapor toolchain/manifest dependencies, stop with a narrow upstream RFC and ask the maintainer for independent approval. The user requested a review and next briefing, not an automatic upstream edit.
