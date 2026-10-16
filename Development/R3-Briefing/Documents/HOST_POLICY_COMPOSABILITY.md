# R3-H — Host Error Policy, Middleware Composition and Observability

**Source of finding:** frozen R2 `Development/R2-HostPolicy/Sources/R2HostPolicy/HostErrorPolicy.swift` and its real HTTP tests.

## R2 controlled example: proven, with limits

An explicitly installed middleware boundary catches *thrown* errors and also replaces already returned `>=400` responses with a closed three-field JSON envelope, emitting one UUID and a typed `PublicErrorEvent`. It preserves ordinary success rendering (raw or escaped per Liquid), denies raw private headers and body fields, and passes 26 failure vectors per environment across Debug/Release/ASan. R2 runs it as a fresh application where it intentionally constructs the middleware pipeline and uses a no-op ambient logger. These are **valid local tests**, not proof it composes with arbitrary preconfigured Vapor middleware.

## H-01 Destructive middleware replacement

Current helper contains `app.middleware = .init()` before adding `Boundary`. Every previously installed middleware may be removed, including potentially necessary authentication, sessions, CSRF, CORS, Content Security Policy, rate limiting, tracing, compression, error serialization and custom audit. A future user could call an `install(on:)` function expecting additive behavior, with a silent security regression.

**Preferred answer:** Avoid a generic name that suggests an additive plug-in when constructing a new pipeline is required. Prove one explicit secure composition model against Vapor's actual beta 4 middleware APIs: ordering of ErrorMiddleware, route log middleware and host boundary; preservation of required existing components; clear host ownership. If Vapor offers no safe introspection/replacement protocol for arbitrary preexisting middleware, **make installation fresh-app-only or require the host to provide/review its full middleware stack**, not a destructively mutating helper on an unknown app.

### Middleware qualification matrix

- Middleware installed **before** the host boundary: prove either preserved and ordered or rejected *before* mutation; never dropped silently.
- Middleware intentionally installed **inside** host boundary: verify both success and error paths, authenticators, sessions, CORS, rate-limit policy, and audit events.
- Test an existing middleware that injects a benign distinct success header; check it survives success and intended error treatment.
- Test preflight OPTIONS and HEAD in a representative host if supported; do not claim general CORS support based solely on GET.
- Test error-handler ordering: a thrown `AbortError` may be caught/serialized before a newly inserted boundary; prove correct placement instead of assuming.
- Emit one closed event exactly once per final handled failure, even when inner middleware also tries to handle it. Preserve request ID uniqueness and do not echo a client-provided correlation ID.

## H-02 Log policy is not just redaction

`SwiftLogNoOpLogHandler` discards every ambient log, not only dangerous error descriptions. This is valid for controlled confidentiality tests but may eliminate operational/audit/security observability in production. The exporter `PublicErrorEvent` has just category/status/requestID and is useful but limited; the host may want typed safe diagnostics or metrics.

**R3 goal:** a separate host-owned logger design that allows an *allowlisted structured event vocabulary* and prohibits raw exception/free text/header metadata without a security review. Show sample host policy initialization, expected effect on framework route/error logging, and explicit trade-offs. Do not install global no-op logging in the `LiquidVapor` library or claim test suppression is suitable for all production hosts.

## H-03 Blanket response rewriting has protocol consequences

The current boundary transforms any returned response with status >=400, maps several statuses and hardcodes Bearer `WWW-Authenticate` for 401. Rewriting an arbitrary prebuilt HTTP failure can discard `Retry-After`, `Allow`, CORS/Preflight, `WWW-Authenticate` challenges, rate-limit metadata and application errors that are already safely handled. Blindly forwarding arbitrary headers could leak secrets; blindly replacing all errors could break client interoperability.

**R3 goal:** define explicit returned-response policy: a host-verified typed allowlist of known statuses, header semantics, clear fallback for unknown errors and a defensive refusal/limitation where needed. Include safe variants for 400, 401, 403, 404, 405, 413, 415, 429 and 503. The `WWW-Authenticate` challenge must reflect the host's actual security model, not always Bearer. Error bodies cannot contain application models, exceptions, path filenames, credentials or private stack traces. A cancellation may be represented as 503 by this *particular host policy* but must not be imposed universally by the adapter.

### Adversarial fixtures

Test a previously installed authentication middleware with a route requiring a principal, a 405 endpoint with an `Allow` header, a 429 rate-limited endpoint with approved `Retry-After`, a 401 Basic/Bearer alternate scheme, a preflight OPTIONS handler that sets approved CORS metadata, a generic future `Error`, a structured public 4xx, an error value with Unicode/synthetic secret sentinels, and 17 overlapping requests that share one immutable renderer. Response body and headers must be evaluated byte-for-byte. Exports and logs must never include secrets from untrusted inputs, while approved safe audit events remain visible in the correct host sink.

## Scope boundary

This is **a host integration example**, not a new `LiquidVapor` middleware product. The source change (if any) belongs under `Development/R2-HostPolicy` and is separately qualified with actual Vapor 5. The production adapter remains thin and retains native errors, explicit `| escape`, cancellation and `Sendable` isolation. Do not add a global logger, hidden middleware or new JSON encoder in the shipping target.
