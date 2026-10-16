# Swift-Liquid-Vapor — R2 Assessment and R3 Control-Tower Handoff

**Review completed:** 16 October 2026
**Incoming:** `Swift-Liquid-Vapor-R2-Return-2026-10-16.zip`
**Next wave:** **R3 — Host-Policy Composability & Exact-Name Registry Preparation**
**Decision:** **ACCEPT R2's executed engineering gates; R2 PARTIAL; PUBLIC RELEASE HOLD**.

R2 proves that the Vapor 5 integration can be executed natively, that a **separately installed host-owned** error/log policy can yield bounded, closed error responses, and that the tested build/test/ASan lanes remain green. It does **not** prove a secure drop-in production middleware module, external CI, full ThreadSanitizer, macOS 26.2 execution, or general scalar-exact runtime partial names.

**R3 is intentionally narrow.** Do not restart or reimplement the adapter. Complete composable host-policy examples and tests, prepare a genuine upstream Swift-Liquid scalar-exact registry RFC, and hand back the owner-facing beta/stable decision and external-CI prerequisites. No upstream source changes, release, push, GitHub Actions activation or toolchain/pin upgrades are authorized without the maintainer's explicit action.

## Contents

| File | Purpose |
| --- | --- |
| `Documents/REVIEW.md` | Full R2 source and evidence audit, including subtle host-policy caveats |
| `Documents/CODEX_R3_KICKOFF.md` | R3 work order, hard boundaries and return requirements |
| `Documents/HOST_POLICY_COMPOSABILITY.md` | Tested-host example vs safe production middleware ordering |
| `Documents/SCALAR_EXACT_REGISTRY_RFC.md` | Separate Swift-Liquid core API design proposal grounded in pinned source |
| `Documents/CI_AND_OWNER_DECISIONS.md` | External runner and approval prerequisites, A/B release paths |
| `Documents/TSAN_PLATFORM_RELEASE.md` | Sanitizer and minimum-OS evidence governance |
| `Documents/RETURN_CONTRACT.md` | Next Codex return-package schema |
| `Documents/GATE_MATRIX.md` | Exact accept/hold/blocked R3 gates |
| `Documents/SOURCES_AND_AUDIT.md` | Exact source SHAs, tested counts and refs |
| `KICKOFF_PROMPT.md` | Ready-to-paste Codex initiation |
| `Fixtures/R3_TEST_MATRIX.json` | Proposed native gate cases, all `NOT_EXECUTED` |
| `Fixtures/SCALAR_NAME_VECTORS.json` | UTF-8 exact identity and canonical-alias adversaries |
| `Reference/ExactNameProbe.swift` | Standalone Swift exact-string registry feasibility proof |
| `Reference/check_exact_name_probe.sh` | Reproducible local probe command |
| `Scripts/verify_packet.py` | Local integrity/static verification |
| `Evidence/*` | Executed source/ZIP/test-probe checks, not native Vapor 5 claims |
| `MANIFEST.sha256` | Hashes of packet files, excluding the manifest itself |

Use `Documents/CODEX_R3_KICKOFF.md` as the full implementation brief. The original R2 ZIP is **not** redistributed or modified by this package; its SHA-256 is pinned in the evidence register.
