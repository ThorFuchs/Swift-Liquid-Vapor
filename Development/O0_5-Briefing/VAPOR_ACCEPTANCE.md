# Vapor 5 Native Integration Acceptance Contract

The `VaporIntegrationTests`, `RendererTests` and `SemanticQualificationTests` are present in the returned source, but **none has a successful full-package native run**. This file specifies what execution must prove without inventing new semantics.

## Gate V0 — The Vapor interface must actually compile

Against the original pinned Vapor 5.0.0-beta.4 `88754c7` and Swift-Liquid 1.3.1 `fb81cf4`:

- `LiquidVaporRenderer: Vapor.ViewRenderer, Sendable`, implementing `for(_ request: Request) -> any ViewRenderer` and `render(_ name: String, _ context: some Encodable) async throws -> View`.
- `LiquidVaporRenderer.for(_:)` must not retain a `Request` or inspect headers, cookies, authentication or body; the method can return the immutable renderer.
- `Application.ServiceConfiguration(viewRenderer: .provided(renderer))` and `withApp(services: ...)` compile under actual Vapor 5, not old Vapor 4 registration examples.
- Complete public example compiled via a small consumer package or explicit Xcode SwiftPM client; internal `@testable` usage does not qualify public API.

## Gate V1 — HTTP and response semantics

| ID | Test | Required outcome |
|---|---|---|
| V01 | HTML text from keyed `Encodable` | HTTP 200; exact UTF-8 body; `.html` response Content-Type, as encoded by Vapor 5 |
| V02 | Named compiled root and suffix alias | Consistent selection and source budget admission for declared supported identity profile |
| V03 | Raw `{{ value }}` | `<b>` remains raw, no silent autoescaping |
| V04 | Explicit `{{ value \| escape }}` | Escapes the expected characters exactly; HTML contexts beyond text remain application responsibility |
| V05 | `include` versus `render` local scope | Inheritance/isolation matches pinned Liquid engine; no Vapor-specific reinterpretation |
| V06 | Failed unknown strict filter | No successful `View`; native error, no diagnostic-recovery fallback |
| V07 | Missing root and missing partial | Typed failure; never fetch from filesystem/network; no successful partial response |
| V08 | Conversion overflow, nonfinite and unsupported Date/Data/Decimal | Terminal checked error; never substitute null or approximate number |
| V09 | Cancellation before conversion, during filter and after output formation | No successful view on cancelled task; preserves cancellation category |
| V10 | 16 concurrent requests through one immutable renderer | Exactly disjoint responses; one failing request does not change other contexts |
| V11 | Header/cookie/authorization/session privacy | Nothing automatically visible as Liquid variables; request projection only explicit, caller-owned |
| V12 | Wrong-kind root model, arrays/scalars at top level | Cannot accidentally be treated as a keyed context; terminal error |
| V13 | Long-source / large-response limits | Native output and source quotas enforced; output String and View Data overlap disclosed honestly |
| V14 | Unknown content type / stream failure | Do not replace Vapor's response semantics or force a half-success result |

Test V04 should use normal Liquid filter syntax in the actual `.liquid` source; Markdown escaping in this file is only for table layout.

## Gate V2 — Concurrency and operational evidence

- Share one `LiquidEngine`, `LiquidVaporTemplates`, and `LiquidVaporRenderer` across at least 16 independent render/route invocations. Include a barrier so truly overlapping execution is exercised; assert no shared mutable context, counter, diagnostics or filter state.
- Test that one host callback throws and other independent requests still succeed with expected bytes. Do not swallow arbitrary host exceptions.
- Carry across the 39 core tests and their ASan/TSan record. Optional **full Vapor** sanitizer tests are separate executed/deferred lanes.
- Cancellation must be observed as a terminal operation, not as a rendered `Liquid error` HTML page.
- Distinguish an engine `LiquidLimits` failure from encoder `Limits` failure and from Vapor HTTP body limits. They're not interchangeable or a single cumulatively metered quota.

## Gate V3 — Reproducible build and platform evidence

Execute Debug and Release on the same pinned manifest and verified complete resolution graph. Record toolchain full build number, arch, OS, SDK, resolved versions, flags, logs and exit codes. Swift 6 strict Sendable checks must be active. Avoid claiming macOS 26.2 runtime support from building on macOS 27 alone. CI coverage and Linux remain explicitly deferred unless separately executed.

## Release decision

- **PASS** only with compiled native Vapor `ViewRenderer`, full HTTP route and tests green, plus a reviewed partial-name policy and accurate resource/supported-version claims.
- **PARTIAL** if some native tests pass but full Debug/Release, route or security tests do not.
- **BLOCKED** if graph resolution and compilation cannot complete. Never fabricate a Vapor witness from source inspection or signature-module smoke tests.
