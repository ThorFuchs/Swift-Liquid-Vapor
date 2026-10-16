# R1 acceptance matrix

| Gate | Status | Evidence / remaining condition |
|---|---|---|
| R1G0 | PASS | Clean c1fea231 baseline; original 803-entry archive verified; frozen direct pins and generated lock preserved |
| R1G1 | BLOCKED | Fresh local cold graph and native builds pass; actual external CI runner unavailable, workflow proposed only |
| R1G2 | PASS | Runtime Unicode counterexamples and suffix matrix executed; decision-ready A/B policy; public choice remains DEFERRED |
| R1G3 | PARTIAL | Real TCP error body/header/log disclosure characterized; fixed-envelope host proposal passes; deployment policy review pending |
| R1G4 | PARTIAL | Full ASan PASS; TSan compile BLOCKED with one-pin repro; macOS 26.2 runtime NOT_EXECUTED; controlled RSS measured |
| R1G5 | PARTIAL | Source/API/provenance/hygiene and inspectable return; initial copyright/license approval pending |

| Native lane | Exit | Seconds | Tests / suites |
|---|---:|---:|---|
| cold-normal-resolve | 0 | 185.45 | build/resolve |
| final-build-debug | 0 | 23.32 | build/resolve |
| fresh-test-debug-third | 0 | 12.28 | 62 / 12 |
| final-build-release | 0 | 328.26 | build/resolve |
| final-test-release | 0 | 244.93 | 62 / 12 |
| isolated-memory | 0 | 3.12 | 1 / 1 |
| full-address | 0 | 583.45 | 62 / 12 |
| full-thread | 1 | 195.4 | NOT_EXECUTED (compile failed) |
| consumer-normal-resolve | 0 | 65.16 | build/resolve |
| consumer-test-debug | 0 | 237.94 | 1 / 1 |
| consumer-test-debug-suspended | 125 | 100.18 | NOT_EXECUTED (disk guard) |
| consumer-test-debug-suspended-accepted | 0 | 113.97 | 2 / 2 |

Gate status distinguishes executed engineering evidence from maintainer decisions.
G2 PASS qualifies the decision-ready evidence, not scalar-exact identity or a chosen
public release contract. G3 retains a release-policy condition because default host
error/log surfaces disclose sentinels; the concrete host recommendation is tested.
G4 does not transfer a newer-OS run to the declared minimum or transfer historical
39-test core sanitizers to the full package. G5 does not authorize publication.

logs/R1/HTTP_ERROR_RESPONSES.json records 60 TCP failure cases per complete configuration,
exact unredacted-safe UTF-8 bodies and hashes, redacted sensitive fixture samples,
media types and header-disclosure assertions. Every response is 500 with no partial
successful View. UNICODE_PARTIAL_PROBES.json records 16 runtime lookups per full
suite. The full raw logs include per-test results and parameter-case counts.
