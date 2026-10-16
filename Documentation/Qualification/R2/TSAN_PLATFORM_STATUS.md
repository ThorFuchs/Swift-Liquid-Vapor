# R2 sanitizer and runtime disposition

Full TSan remains **BLOCKED, tests 0** under the frozen compiler and Collections
1.6.0 graph. The immutable R1 full-package failure and one-pin plain-Debug/pass,
TSan/compile-fail control remain authoritative. R2 does not spend another full
build repeating an unchanged diagnostic, remove concurrency tests, disable the
trait, suppress the sanitizer or change toolchains/dependencies. No runtime
race-free result is inferred from the earlier Liquid-only TSan pass.

[TSAN_ISSUE_DRAFT.md](TSAN_ISSUE_DRAFT.md) is a complete sanitized report with
minimal original fixture, exact revision/trait, environment, high-level argv,
observed diagnostic and full failing frontend command. Named substitutions
replace machine-local paths. The provenance JSON links it to original raw log
hashes. Root cause is unproven; no issue was submitted.

ASan evidence covers the unchanged adapter/core tests; new host example is
qualified separately. TEST_REPORT distinguishes fresh R2 runs from carried R1
receipts and includes instrumentation provenance. No ASAN_OPTIONS/TSAN_OPTIONS
suppression is introduced.

Actual local runtime is macOS **27.0**, arm64. macOS **26.2 NOT_EXECUTED**: no
configured 26.2 host/VM endpoint was supplied and no supported VM command was
available in the inspected environment. No OS/VM was installed or invented.
The manifest's 26.2 deployment declaration and compiler target are compile-time
facts; they are not a 26.2 runtime witness. The R1 SDK/load-command discrepancy
is retained as observation, not proof of a toolchain defect. The reviewed selected
SDK remains 27.2. No platform minimum or compatibility claim was changed.

Owner actions: separately approve filing the report, or authorize a supported
toolchain/graph evaluation and all native requalification; provide a genuine
26.2 runtime, or sign a clearly scoped prerelease exception. Neither exception
nor upgrade is approved here. No stable/general platform support is claimed.
