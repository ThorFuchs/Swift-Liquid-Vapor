# R3 host composition decision — development example only

Accepted locally for qualification; deployment approval remains with the host owner.

At Vapor `88754c79b3bb298e2ff2765b092691aae8c757b1`, `Middlewares.use` appends by default or inserts at index zero. `resolve()` exposes the array. `Array.makeResponder` reverses that array while wrapping the route responder: the first registration is outermost. `DefaultResponder` applies it to both matched and not-found responders, after route-specific middleware has been attached. HEAD selects an explicit HEAD route, then GET; the server omits the entity body. A method mismatch becomes 404 here, not automatic 405. The host must supply a reviewed 405 decision and Allow methods.

The application initializer installs `RouteLoggingMiddleware` followed by default `ErrorMiddleware`. The first logs the decoded path; the second reports the raw error and request metadata, copies Abort headers/reason and uses compiler configuration for unknown-error detail. An application environment name alone does not redact those values. `ServiceConfiguration` accepts a provided view renderer but has no middleware initializer parameter. Middleware is freezable before boot. Merely appending a boundary leaves a serializer outside it; merely prepending cannot undo raw log emission. No generic retrofit is certified.

## Explicit construction

`HostErrorPolicy.pipeline(reviewed:metadata:export:)` returns a NEW middleware configuration. It never accepts or mutates an application. `install(on:)` is removed. The host explicitly assigns a complete reviewed stack before boot. This is a construction API, not an additive installer on unknown applications. No introspection can prove an arbitrary middleware's confidentiality or authentication behavior.

```swift
// Fresh app; renderer is provided at initialization, inside the scoped ambient logger.
let app = try Application(.production, services: .init(viewRenderer: .provided(renderer)))
let reviewed: [any Middleware] = [
    cors,                 // fixed configured origin/methods, no reflection of arbitrary input
    app.sessionsMiddleware,
    hostAuthentication,
    hostCSRF,
    hostRateLimiter,
    hostTracingAndAudit,
]
app.middleware = HostErrorPolicy.pipeline(reviewed: reviewed, metadata: approvedPolicy, export: closedExporter)
```

The above names describe host-owned layers, not new implementations shipped here. Each real host must list its own layers and review their order, session driver, credentials, CSRF, CORS, tracing and rate policy. The example does not implement a generic authorization product. Preconfigured hosts must reconstruct a reviewed list themselves; do not call this a preserving installer or overwrite an unknown stack. Do not append outer response modifiers after review. No library global bootstrap or adapter code changes occur.

The outer boundary catches thrown failures and reconstructs returned failures **after** all reviewed layers finish. Existing side effects/auth/session checks execute. Arbitrary inner response headers, cookies and bodies are not forwarded on failures. Middleware that requires session-cookie rotation on an error needs another typed policy extension and review; this example drops Set-Cookie on failure. Inner default ErrorMiddleware is exercised adversarially in tests: the outer boundary still scrubs its response; its raw logger is suppressed by the lifecycle's scoped NoOp handler. The recommended stack omits both default serializers/loggers entirely.

## Response contract

| Input | Final behavior |
| --- | --- |
| 200–299 | Trusted host success unchanged, including native CORS preflight; no general success-content scrubber |
| 400/401/403/404/413/415 | Same status; fixed code + UUID envelope |
| 405 | Same status only with nonempty typed Allow methods; otherwise closed 500 |
| 429 | Same status; optional bounded numeric Retry-After and RateLimit-Limit/Remaining |
| 503 | Same status; optional bounded numeric Retry-After; typed cancellation has code `cancelled` |
| 1xx, 500, other 4xx/5xx, redirects 3xx | Closed 500; unsupported policy decision, never a success or arbitrary Location |

The host must supply a metadata policy and choose Basic or Bearer for 401 via a finite enum; there is no implicit challenge choice in the pipeline API. The realm is the example's fixed literal. This is not inferred from an error header. Hosts using another scheme/realm must extend and requalify their own policy. Retry seconds and rate counts are UInt16; remaining is bounded by limit. Allow uses a finite method vocabulary. CORS error metadata uses one fixed reviewed origin and methods; the decision checks an exact approved origin, never echoes arbitrary origins. Successful preflight uses real Vapor CORSMiddleware, inside the boundary. The closed JSON has exactly `error`, `code`, `request_id`. HEAD keeps status/headers and has no wire entity. Unknown status/redirect fallback is deliberate example limitation, not protocol-wide advice.

## Observability

Ambient `Logger.current` uses a **scoped** NoOp handler throughout initialization, serving and shutdown. This discards harmless framework diagnostics as well as secrets. It is not selective redaction or a universal production recommendation. Direct file writes, custom logger instances and arbitrary host code are outside this contract; trusted host code must not install alternate raw sinks.

`PublicErrorEvent` is the separate closed vocabulary: one terminal failure per handled response; optional `authentication_denied`/401 and `audit_denied`/403 events. `auditDenied` uses task-local request ID and returns no event outside the boundary. It carries no Request/error/principal/cookie/free text. The dedicated `loggingExporter` emits constant `host_policy_event` plus category, numeric status and generated UUID. The host must construct a dedicated handler with **no inherited metadata**, review retention/access/backpressure, and use counters/typed fields for needed diagnostics. Do not point it at an ambient metadata-enriched logger. Tests capture this actual SwiftLog sink and correlate audit and terminal IDs. They also attempt raw ambient secret messages; output scanners verify absence. This preserves the tested security audit vocabulary while clearly documenting lost ambient diagnostics.
