# O0/O1 Native Qualification Gates

**Do not label this bootstrap production-ready until native Swift 6.4 + exact Vapor 5 / Swift-Liquid qualification passes.** Tests reported by the control tower on compatibility shims do not substitute for these gates.

| Gate | Goal | Must-pass result | Evidence artifact |
|---|---|---|---|
| O0.0 | Reconcile Swift 6.4, Xcode, Vapor 5 beta, Liquid 1.3.1 | Resolved exact SHAs match lock and `Package.swift` | `BASELINE.json` |
| O0.1 | Native build | Library builds Debug and Release; Swift6 Sendable witness compiles | Build logs and exit codes |
| O0.2 | Native unit tests | Typed encoding, source admission and renderer tests all pass | Swift Testing logs |
| O0.3 | Actual Vapor route | `Application.ServiceConfiguration(... .provided)` + `VaporTesting.withApp`, HTTP 200 and HTML bytes | Route test log |
| O0.4 | Packaging/source law | Zero alternate rendering engines; direct dependencies only Liquid/Vapor | Static audit, manifest |
| O1.0 | Encoder semantic completeness | Optionals, duplicate keys, nested/super encoders, failure/cancel, number boundaries | Adversarial vectors |
| O1.1 | Template-source and security | Suffix/alias, partials, traversal, entire registry admission, missing names | Bundle tests, source audit |
| O1.2 | Output and error fidelity | HTML raw/escape, Liquid errors/strict filters, native quota/cancel | Error and HTML fixtures |
| O1.3 | Concurrency | 16+ simultaneous renders with shared immutable instance, independent contexts | Deterministic concurrency log |
| O1.4 | Budget/retention | Local budget boundaries, string/Data overlapping buffers, no false cumulative claims | Resource matrix |
| O1.5 | Documentation and return | Public sample compiles; risk matrix accurate, tags/legal notes, return ZIP | Handoff dossier |

## Required commands on the development Mac

```bash
swift --version
swift package resolve
swift build -c debug
swift test -c debug
swift build -c release
swift test -c release
python3 Scripts/verify_bootstrap.py
```

Record all tool versions, exact commit/Package.resolved snapshots, environment and return codes. All source-format and sanitizer lanes must be declared as executed or deferred; do not invent output. Do not run a significant performance benchmark inside this implementation wave—EngineBench owns peer and throughput testing.

## Failure handling

- A failed `Model.encode(to:)` may leave local boxes allocated; **never** return a partially constructed model or `View`.
- A parser/renderer cancellation or operational resource failure is terminal for that invocation.
- A missing template/root may fail before encoder work and must not attempt network or path lookup.
- An unexpected ABI/API change in beta Vapor blocks the release; rebase pins deliberately and record differences.
- If an upstream Swift-Liquid fix is needed (e.g. scalar-distinct dictionary partial identities), provide a separate, tested upstream proposal instead of editing Swift-Liquid in this package session.
