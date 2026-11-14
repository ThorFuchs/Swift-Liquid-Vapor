# Swift-Liquid-Vapor

> **Swift-Liquid 2.0 integration — PUBLIC RELEASE HOLD.** This branch selects
> the published Swift-Liquid 2.0.0 release for the additive exact-name and rich
> rendering route. The local adapter graph passed 74 tests each in Debug,
> Release and ASan; real Content-issued exposure integration remains open.
> See the [current qualification record](Documentation/Qualification/Liquid2-2026-11-14/STATUS.md).

> **R3 host composition · 2026-10-16 — PUBLIC RELEASE HOLD.** The development-only
> [R3 dossier](Documentation/Qualification/R3/STATUS.md) supersedes R2's generic host
> installation guidance. Its historical receipts describe the former frozen graph.

**Vapor 5 integration for the dependency-free Swift-Liquid template engine.**

> **R2 release policy · 2026-10-16 — PUBLIC RELEASE HOLD.** See the
> [R2 dossier](Documentation/Qualification/R2/STATUS.md) for the locally hardened
> CI trust model, explicit host error/log example, Unicode A/B decision and
> external prerequisites. No remote CI or minimum-OS runtime is implied.
>
> Preserved **R1 baseline — PARTIAL:** Native Swift 6.4 Debug,
> Release and full ASan pass 62/62 tests each. Fresh cold resolution regenerated
> the same genuine 31-pin lock; the independent TCP consumer passed 2/2. Full TSan
> is blocked by a reproduced Swift Collections compilation diagnostic. Remote CI,
> macOS 26.2 runtime and maintainer release decisions remain open. See the
> [R1 dossier](Documentation/Qualification/R1/STATUS.md).

The historical qualification used the reviewed release SwiftPM with Xcode's
matched compiler, SDK and manifest/plugin libraries. Default Vapor error responses and
logging need a reviewed host policy before public deployment; the dossier includes
actual disclosure probes and a tested middleware proposal. No release is published.

The independent [development host policy example](Development/R2-HostPolicy/README.md)
constructs a complete reviewed middleware stack for a fresh application. It does
not preserve arbitrary existing middleware or automatically configure logging.
The host separately binds a scoped NoOp ambient logger and a dedicated typed sink;
benign diagnostics are discarded too, and other sinks are outside that policy. It preserves defined 4xx classifications and typed
cancellation, and rebuilds private failures from closed public fields. Review its
authentication/header/observability trade-offs before adoption; the adapter does
not install middleware or make default Vapor error responses confidential.

This is a **standalone Git repository and a standalone SwiftPM package**, with one library product, `LiquidVapor`. Neither Swift-Liquid nor Vapor needs to depend on this package. It brings no additional JSON library or second Liquid language implementation.

## Why a sibling repository?

The base `Swift-Liquid` supports Apple platforms with **zero external dependencies**. Vapor 5 requires a newer platform baseline, networking/HTTP infrastructure, and its own beta release cadence. Keeping the integration in a separate repository avoids expanding the core engine's dependency resolution, supported-platform matrix, security surface, and release lifecycle.

```text
Swift-Liquid                      vapor/vapor (Vapor 5 beta)
     └──────────────┬──────────────────────┘
                    ▼
          Swift-Liquid-Vapor
                 LiquidVapor
            ┌────────┴─────────┐
     Template bundle     Checked Encodable model
            └────────┬─────────┘
                     ▼
            Vapor ViewRenderer
              (async View)
```

## MVP behavior

- Conforms to Vapor 5's `ViewRenderer: Sendable` using `render(_:_: ) async throws -> View` and `for(_ request:)`.
- Uses `Application.ServiceConfiguration(viewRenderer: .provided(renderer))` **at app initialization**, not the legacy Vapor 4 `app.views.use(...)` API.
- Reuses immutable `LiquidTemplate` objects in an explicitly supplied, compiled template bundle; no filesystem, network, or automatic cache.
- Offers an isolated `LiquidVaporContextEncoder` for trusted `Encodable` application models; requires keyed roots, rejects duplicate exact keys, out-of-Int integers, nonfinite floating-point numbers, `Date`/`Data`/`Decimal` without explicit policy, and enforces finite structural limits.
- Preserves **Shopify Liquid escaping semantics**. Vapor returns `text/html`, but raw Liquid interpolation does **not** become automatically HTML-escaped. Use `| escape` for untrusted HTML-visible data.
- Makes no automatic `Request` objects/headers/cookies/session data template-accessible; developers explicitly encode desired context.
- Native Liquid engine errors, quota failures, unexpected custom filter errors, and `CancellationError` propagate. No success response on a failed render.

Template declarations reject ambiguous names, but runtime root/include/render
lookups use canonical-equivalent Swift String dictionary identity. ASCII names
alone do not prevent non-ASCII aliases such as Kelvin sign and K. Use trusted
templates and trusted selection values; do not authorize arbitrary template
selection through this lookup API. The public policy choice remains deferred in
[ADR-004](Documentation/Decisions/ADR-004-PARTIAL-NAME-RELEASE-POLICY.md).

**Render-scope migration:** Swift-Liquid 2.0 makes original host
inputs visible inside `{% render %}` partials. Caller-local assignments remain
isolated, and explicit partial bindings remain available. The earlier Liquid
1.3.1 baseline hid those host inputs. Treat every reachable template as able to
read the host values supplied for that render; do not use partial scope as an
authorization boundary. The adapter does not automatically add request data.
Liquid 2.0 also rejects an `include` executed inside a `render` subtree.

Liquid 2.0 evaluates dynamic include names first in this adapter's ordinary
parsed-template dictionary. Its source-dictionary APIs also parse selected
partials lazily; this adapter's ordinary bundle remains eagerly parsed. The
explicit exact registry retains literal-first include lookup. Neither adapter
route implicitly installs the source-dictionary resolver or performs template I/O.

## Developer usage — Vapor 5

For the additive `LiquidVaporExactTemplates` and `LiquidVaporExactRenderer`,
use `.standard` for ordinary Encodable/`LiquidObject` rendering, or explicitly
select `.closedSystemV1` and call `renderRich(_:environment:)` with an admitted
`LiquidSystemEnvironment`. This generic core environment does not certify Content
issuance, trusted HTML placement or response-owner lifetime. It is not an
automatic request projection and is not a replacement for host error policy.
An unavailable system property throws; a failed render never returns a partial
successful view. A profile mismatch throws `LiquidVaporExactError` without
adding a case to the existing `LiquidVaporError` enum. Exact identity is not a
template authorization policy.

```swift
import LiquidVapor
import Vapor

struct Page: Encodable, Sendable {
    let title: String
}

let templates = try LiquidVaporTemplates([
    .init("home", "<h1>{{ title | escape }}</h1>")
])
let renderer = LiquidVaporRenderer(templates: templates)
let services = Application.ServiceConfiguration(
    viewRenderer: .provided(renderer)
)
let app = try Application(.development, services: services)

app.get("home") { request async throws -> View in
    try await app.viewRenderer.for(request).render(
        "home", Page(title: "Hello from Liquid")
    )
}
```

Vapor 5's `Application` is initialized with the services; the example omits application run/shutdown setup. See `Examples/MinimalVapor5.swift.example` and the `VaporIntegrationTests` test using `withApp` from VaporTesting.

## Install / qualify

The local integration branch selects these revisions in `Package.swift`:

- Swift-Liquid **2.0.0**, commit `390016a96a64a558bdc7844a0a456bf601156307`.
- Vapor **5.0.0-beta.4**, commit `88754c79b3bb298e2ff2765b092691aae8c757b1`.
- Tools **Swift 6.4**; Vapor 5 declares a **macOS 26.2** minimum; Linux requires a separately qualified toolchain.

`Documentation/References/UPSTREAM_LOCK.json` describes the historical Liquid
1.3.1 baseline; it is retained as historical evidence. The preceding local
candidate `902ecad` and its qualification remain historical as well.

The historical native tool selection and bounded reproduction commands are documented
in `Documentation/Qualification/O0_5/TOOLCHAIN_SELECTION.md` and the return's
`TOOLCHAIN_AND_COMMANDS.json`. Setting only DEVELOPER_DIR did not unblock the
bundled Xcode package manager. That qualified selection used installed SwiftPM 6.4
release with Xcode's real compiler, SDK and manifest/plugin libraries, retaining
SDK validation and sandboxing. Do not infer support for every Swift 6.4 binary.

```sh
python3 Scripts/verify_bootstrap.py
```

Historical Swift 6.2.1 shim evidence and the earlier partial native return remain
separate from the successful O0.5 native logs. The current graph's sanitizer
outcomes are recorded in the Liquid 2.0 integration status; the R1 dossier
describes its earlier graph. Other runtime platforms and a unified allocation
ledger remain unqualified.

## Status / roadmap

The table records the earlier baseline. See the [Liquid 2.0 integration status](Documentation/Qualification/Liquid2-2026-11-14/STATUS.md)
for the current graph and test results.

| Layer | Observed qualification | Remaining gate |
|---|---|---|
| Manifest and pins | Genuine 31-pin resolution and native builds | Deliberate upgrade gate |
| Vapor 5 ViewRenderer | Native Debug/Release compile and runtime witnesses | Maintainer acceptance |
| Immutable templates | Full native tests | Deferred partial-name release policy |
| Checked Encodable bridge | Original core and full native tests | Cumulative accounting / measured retention |
| Request isolation | 16 successes + one failure, barrier overlap 17 in memory and over TCP | No implicit request projection |
| Loaders / caches | Not implemented | Separate authorized wave |
| Stable Vapor releases / other platforms | Not qualified beyond exact beta/host | Separate native qualification |
| HTTP streaming | Not implemented | Separate API and failure contract |

**Start Codex with `AGENTS.md` and `CODEX_KICKOFF.md`.** They define the exact first implementation gates and the return package expected by the control tower.

## Contents

- `Sources/LiquidVapor`: initial typed encoder, compiled template bundle and Vapor renderer.
- `Tests/LiquidVaporTests`: Swift Testing contracts, including VaporTesting end-to-end route fixture.
- `Documentation/Architecture`: semantic constitution, source/storage, encoding, async/rendering, security, limits.
- `Documentation/Decisions`: ADRs and rejected coupling decisions.
- `Documentation/Qualification`: acceptance matrix, executable gates, return schema.
- `Documentation/References`: upstream pins and source-API references.
- `Examples`: reference application snippet.
- `Scripts`: packet integrity and static dependency audit.
- `Evidence`: executed native O0.5 receipts and separately labeled historical evidence.

## License

Apache-2.0 for the new original scaffold, subject to the maintainer's final approval prior to publication. Upstreams are third-party packages fetched through SwiftPM; no Swift-Liquid or Vapor source is copied into this starter. See `NOTICE` and `THIRD_PARTY_NOTICES.md`.

## Content Collections interface response

The [23 October owner response](Documentation/Interfaces/ContentCollections/2026-10-23/README.md) records the historical API and upstream handoff. The later [integration checkpoint](Documentation/Interfaces/ContentCollections/2026-10-29/END-TO-END-COORDINATION.md) tracks the selected candidate and real Content-owned prerequisites. Existing ordinary APIs remain available; Content end-to-end acceptance is not claimed.
