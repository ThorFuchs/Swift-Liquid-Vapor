# R3 capability and release matrix

| Capability | Scope / disposition |
| --- | --- |
| Shipping LiquidVapor APIs, native rendering, encoding/resource semantics | Unchanged R2 qualified source and frozen graph; no R3 adapter functionality |
| Explicit full middleware configuration | R3 development example; caller declares reviewed stack; no generic retrofit installer |
| Sessions/auth, middleware side effects and safe response metadata | Real native TCP host suite, exact counts and lanes in HOST_POLICY_TESTS.md |
| Closed host diagnostics | Dedicated typed sink; ambient NoOp trade-off explicit; no free-form logger redaction claim |
| 400/401/403/404/405/413/415/429/503 | Fixed-envelope policy; 405 needs typed Allow; finite Basic/Bearer example challenges |
| CORS | One fixed example origin, typed error metadata plus real native preflight; not a generic CORS product |
| Redirects / unknown errors / error session cookies | Redirects/unsupported statuses closed 500; Set-Cookie on errors unsupported; host extension requires review |
| Cancellation | Suspended render cancels terminally with no partial View; example 503; not a client-disconnect cancellation proof |
| Concurrent isolation | 17 overlapping native HTTP operations, 16 successful independent renders and one failure |
| Raw HTML / escaping | Liquid's original raw default preserved; explicit escape remains template/host responsibility |
| Exact root allowlist | Existing host UTF-8 comparison only; no nested name enforcement claim |
| Exact registry | RFC and conditional upstream packet only; no implementation or new conformance PASS |
| External CI | BLOCKED; absent remote/runner/run URL; local model and operator checklist only |
| Full TSan | BLOCKED compiler failure before tests; no new rerun or graph workaround |
| macOS 26.2 runtime | NOT_EXECUTED; actual runtime macOS 27.0 |
| Legal / naming A or B / public beta-stable | PENDING owner approval; B recommended for stable |
| Publication | HOLD; no remote create/push/merge/PR/tag/release/settings/license mutation |
