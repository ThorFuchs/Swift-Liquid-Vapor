# R2 Host-Owned Production Error and Logging Contract

## What R1 proved

An actual 15-category, real-TCP test matrix under four configurations captured 180 responses across Debug, Release and ASan. Normal Vapor Debug error responses can surface a `LocalizedError`/host description even for an app instantiated with `.production` because the default masking switches on compilation mode. Release ordinarily masks generic errors, but `AbortError` reason and header metadata remain exposed in Release. The default logger may record raw errors and headers, including synthetic sentinels. The reviewed fixed-envelope middleware fixture eliminated known response disclosure when used intentionally, but it replaced all failures with the same 500 and disabled raw error logs; it was **test-only**.

## Decision principle

Keep `LiquidVaporRenderer` as a thin, throwing adapter. Let the **hosting Vapor application** select error responses and logging policy. Do not silently install a global middleware in `LiquidVapor`; do not claim that default Vapor `.production` alone guarantees safe disclosure or that user-defined filters are safe.

### Default recommended shape for application example

- A *host configuration recipe* or optional explicitly invoked helper in the **example/test layer**, not automatic library behavior.
- Public errors have allowlisted status and stable, generic, code-based reason; no internal paths, raw template names, model content, filter messages, Authorization/Cookie, User-Agent or arbitrary host `AbortError` headers are echoed. Opaque correlation IDs may be included only if generated/validated safely.
- Authentication/authorization and expected 4xx failures may be mapped to the host's own generic 401/403/404 contract; unexpected errors, template errors, encoding errors, operational errors and cancellations must not leak private descriptions. A uniform 500 for all errors is not automatically acceptable for a real application: assess status integrity and middleware ordering.
- Server logs use an allowlist of structured *error category + request ID + status*; raw `Error` descriptions, header dumps, principal/session objects and model context are not sent to default external log sinks. The host may retain a separate controlled internal debugging path only under explicit authorization.
- Avoid error middleware that catches **after** the default Vapor handler already serialized a leaking response. Verify ordering and replacement at the actual application service configuration.
- Preserve `CancellationError` semantics at the render boundary; do not publish partial views when cancellation happens after the model/filter suspends. Do not claim automatic propagation of network client disconnect without a separate test.
- Liquid output semantics remain ordinary Shopify Liquid: raw output by default and `|escape` opt-in; host HTML context safety remains separate from error redaction.

## R2 acceptance vectors

Real TCP responses on both Debug and Release against `.development`, `.testing`, `.production` and reviewed host policy: missing root, missing partial, invalid model, unsupported Date/Data/Decimal, range overflow, NaN, source/output quota, ordinary filter throw, strict filter, controlled continuation-cancel, specially crafted `AbortError` with reason/header sentinel, JSON response body with nested Unicode sentinels, unique `User-Agent`, Cookie, Authorization and session principal. For every applicable public failure, prove no sentinel in body **or headers** and no partial output; log capture must prove any external sink sees only sanitized structured categories. Verify intended status/media type, correlation identifier behavior and correct isolation across 17 concurrent operations.

Return a policy decision and a self-contained executable example. Never claim the host is safe because tests hardcoded 15 known error strings: tests are necessary but the design must have a general failure-closed rule for unknown future error types.

## Release policy

**HOLD public deployment until host-side policy is approved and documented.** An engine package without built-in HTTP middleware may still be released for trusted integrators with a prominent integration security contract, but do not label a raw default Vapor stack production hardened. Consider whether the user wants such a prerelease in the maintainer decision sheet; never make that choice silently.
