# R1 — HTTP failure disclosure, HTML semantics, and cancellation

## Already verified in O0.5

- `LiquidVaporRenderer` conforms to real Vapor 5 `ViewRenderer` and shares no mutable request state. `for(_:)` returns `self`; it does not retain the Request or project headers, cookies, session or authentication into Liquid context.
- Two public render entries use a shared final publication helper that checks cancellation before and after the `String → Data` copy.
- Successful route body bytes, raw versus explicit Liquid `escape`, Unicode scalars, 17 overlapping test requests, live TCP and 500 failure statuses were tested.
- Test was run using VaporTesting and a real hosted Vapor service; this is not a streamed-response or arbitrary middleware security certification.

## Remaining error-path checks

`Tests/LiquidVaporTests/VaporIntegrationTests.swift::failedOperationsNeverBecomeSuccessfulHTTPViews` verifies status 500 but does not compare the final error response body or response metadata for secret disclosure. In R1 add an error-output suite that, with **populated** Request cookies, Authorization header, authenticated Principal, session and model sentinels, exercises each existing failure category and asserts:

1. HTTP is not 2xx; no partially rendered `prefix...suffix` is published as successful `View`.
2. None of the known secrets or internal model values appear in response bytes, headers, error bodies, public logs or exceptions exposed to an unauthenticated client. Retain logs only with redaction.
3. The actual `Content-Type`/charset behavior is reported, distinguishing Vapor's `.html` success media type from default error middleware.
4. Confirm error contract under `.development`, `.testing`, and a production-like Vapor error configuration; do not assume all environments expose identical debug diagnostics. If development intentionally emits error details, document the policy and avoid recording real secrets in production fixtures.
5. Exact reported 500 status and Vapor error-envelope are framework outcomes, not adapter-owned policy. Propose rather than silently change status mapping. A host-defined `Encodable` or custom filter throwing `Error` is trusted host code and can include secrets in descriptions; treat logging and error middleware as independent surfaces.
6. Early cancellation before model encoding; cancellation during host/filter awaiting; cancellation after actual Liquid output but before publishing the final `View`. No completed View on a cancellation path. Do not claim client-disconnect cancellation without a dedicated test.

## HTML safety contract

Shopify Liquid does **not** autoescape. `{{ untrusted }}` remains raw text; `{{ untrusted | escape }}` applies Liquid's explicit escaping. A View holding `Data` normally emits HTML. That does **not** make unescaped template output safe in HTML, attributes, URLs, CSS or JavaScript contexts. Never implement Leaf-style default autoescape in this adapter—it would change language compatibility.

Optional future `safeHTML` host policy or linter belongs to an independent proposal with context-sensitive security tests. Presently document explicit escaping and recommend CSP and trusted-template policy at application level.

## Bounded outputs

The adapter's finite model encoder and native Liquid engine enforce independent logical budgets, including renderer `outputBytes`. The resulting String and View Data can both be resident. Document that this is a buffered operation and does **not** constitute a process-RSS bound or support for streaming/backpressure. Test accepted/rejected byte boundaries and count exact UTF-8 bytes (including emoji and combining marks). Do not promise partial streaming.
