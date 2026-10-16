# R3 Gate Matrix and Acceptance Decisions

**Default decision:** accept R2's native engineering qualification; **hold all publication**. R3 is a narrow technical/design close-out; no source/public contract changes without a confirmed test and authorization.

| Gate | Work | Exit evidence | Blocker behavior |
| --- | --- | --- | --- |
| **R3-G0** | Reconcile frozen source, exact upstream commits and original R2 evidence | `f9c85e8` baseline, 31-pin lock, clean branch, source SHA map, unchanged production API | Stop if unaccounted source/lock drift |
| **R3-G1** | Correct development-only host-policy composability and observability | Vapor 5 middleware-order ADR; safe usage pattern or restricted fresh-app-only helper; existing auth/session/CORS/audit retained or explicit construction; no silent reset | If generic preservation not possible, restrict helper and document true limitations |
| **R3-G2** | Native HTTP/security regression of G1 | Actual Vapor 5 Debug/Release: allowed status/header semantics, 26 failure categories and 17 concurrency/parked cancellation cases, typed safe event logs; full ASan where feasible | No deployment claim from a local static model or signature shim |
| **R3-G3** | Upstream scalar-exact registry RFC **only** | Separate source-pinned RFC with exact Unicode identity and all root/literal/dynamic include/render pathways, old API migration and conformance matrix | Never edit Swift-Liquid or claim the adapter fixed the core without a separate approval |
| **R3-G4** | External CI and platform owner action dossier | Actual runner workflow/service-side restrictions verified, real clean run ID **if remote exists**; otherwise owner-ready checklist with BLOCKED status | No fabricated URL, no persistent untrusted PR execution, no unsanctioned repo creation |
| **R3-G5** | TSan, notice and release-go decision | TSan source issue retained; macOS 26.2 runtime witness if available or NOT_EXECUTED; license/NOTICE beta-vs-stable choice documented with approval status | No TSan PASS from a compiler failure, no macOS 26.2 from SDK target alone |
| **R3-G6** | Full return and next programme | Source diff/bundle, complete logs, gate statuses, explicit GO/HOLD, owner decisions and next upsteam/adapter wave, SHA-256 manifest | No push/merge/tag/release/package registry without authorization |

## Completion categories

- **R3 engineering PASS**: the changed host *example* is source/test qualified and neither core nor adapter semantics regressed; upstream RFC and owner dossier are complete. This does not imply public release.
- **R3 PARTIAL**: a true blocker remains (CI remote, middleware ordering, native test environment or owner decision); no fabricated success. Good, complete local evidence still counts.
- **R3 RELEASE HOLD**: default. Any public prerelease needs separately approved owner choice, notices, host security contract, exact support claims and external CI/security posture.

## Explicit ownership separation

`Swift-Liquid-Vapor` may own development examples, docs, tests, CI configuration and immutable evidence. The `Liquid` engine owns exact partial selection and cannot be silently patched from this session. A new Swift-Liquid code track must be a **separate approved branch/PR** with its own compatibility qualification. EngineBench and LQ1/LQ2 remain independent.
