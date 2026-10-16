# Swift-Liquid-Vapor — O0/O1 Control-Tower Review and O0.5 Next Wave

**Issued:** 16 October 2026 · **Scope:** rigorous review of first return; focused next-wave authorization proposal.  
**Primary evidence:** user-supplied `Swift-Liquid-Vapor-O0O1-2026-10-16.zip`; preserve that archive unchanged.  
**Returned commit:** `c594cd30527bb725a31662144df5efcf0e4aaea5` on `codex/o0-o1-native-qualification`.  
**Disposition:** **ACCEPT native core qualification provisionally; HOLD full O0/O1 completion and every release/publication claim.**

The return contains successful native Liquid-core tests and clean sanitizer lanes, but no native Vapor 5 full-graph build, ViewRenderer conformance witness, VaporTesting route result, or HTTP response qualification. The next wave is not a new feature sprint. It is the **O0.5 SwiftPM graph/build unblock and native integration qualification** wave.

## Packet contents

| File | Purpose |
|---|---|
| `REVIEW.md` | Independent findings, strengths, limits and source-level observations |
| `CODEX_O0_5_KICKOFF.md` | Normative gated next-wave instructions |
| `SWIFTPM_DIAGNOSTICS.md` | Reproducible, evidence-led resolver/toolchain fault isolation |
| `VAPOR_ACCEPTANCE.md` | Native Debug/Release/HTTP/concurrency/error/security test obligations |
| `SEMANTIC_DEBT.md` | Partial identity, accounting, source loading and encoding follow-ons |
| `KICKOFF_PROMPT.md` | Short Codex session starter |
| `SOURCE_AND_EVIDENCE.json` | Machine-readable pins, observed results and provenance |
| `Fixtures/next_cases.json` | Proposed next acceptance cases (not executed) |
| `Scripts/graph_matrix.py` | Optional diagnostic *helper* to generate Vapor-only, Liquid-only, combined repros and execute bounded sequential resolves/builds on Mac; dry-run does not access network |
| `Scripts/verify_packet.py` | ZIP packet schema, path and SHA-256 self-verification |
| `MANIFEST.sha256` | Hashes of this package's files, excluding its own manifest |

## One-sentence handoff

> Preserve the real-Liquid core work at `c594cd3`, isolate the Vapor 5 SwiftPM graph stall without changing source pins or upstreams, prove native `ViewRenderer` and HTTP correctness, then return a complete qualification dossier; leave broader integration architecture for subsequent authorization.

This package does **not** modify the user's repository or repackage the primary Codex return. The independent review used the uploaded archive, SHA-256 manifests, complete Git bundle and recorded command logs. Native Swift 6.4/Vapor 5 was not executed in the control-tower Linux runtime.
