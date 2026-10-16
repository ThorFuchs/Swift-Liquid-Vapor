# Threat model — Liquid templates in Vapor HTTP responses

## Important default: no implicit HTML safety

The default Vapor 5 `View` sends `text/html`. Swift-Liquid is a Shopify-compatible renderer and does **not** automatically escape ordinary `{{ value }}` output. A template author must use `escape` (and future dedicated URL/attribute/JS/CSS context-aware policies) whenever rendering untrusted values into an HTML context. The application cannot rely on text/html or a `View` value to sanitize content.

Tests must verify raw `<script>` strings remain raw without a filter, and `| escape` converts them correctly. Also verify arrays, objects, nested structures, custom filter returns and strings containing invalid HTML context delimiters; a one-size-fits-all HTML escape function does **not** secure inline JavaScript, styles, or URLs.

## Trust boundaries

- **Template source:** initially caller supplied trusted code, parsed at application setup. Liquid does not grant access to arbitrary host functions or files. If user-authored templates are accepted, constrain filters, recursion, render quota, output size and source scope accordingly.
- **Model data:** `Encodable` is trusted code; it can execute arbitrary work while encoding. The adapter validates values emitted but is not a sandbox for custom implementations.
- **Host filters:** async custom `LiquidFilter` closures can perform side effects and I/O. Engine does not auto-grant credentials or global request handles. Filter callbacks must have own authorization, cancellation and data-handling guarantees.
- **HTTP request:** no automatic access to request/cookies/credentials/session information. Host handler passes explicit typed context only.
- **Filesystem/network:** none in starter. When introducing sources, prevent path traversal, symlink escape, cross-tenant lookup, external ref fetching and time-of-check/time-of-use aliasing.
- **Response:** no successful `View` on thrown errors; no stdout/log dump of request values or rendered sensitive content; output size and cancellation checked by LiquidEngine and adapter.

## Required security fixtures

1. `<script>alert('x')</script>` raw and `| escape` output.
2. URL injection, quote/ampersand HTML attribute contexts, textarea and scripts; documentation must avoid suggesting plain HTML escaping is enough for all contexts.
3. Missing and null values, partial aliases, dynamic partial selection, attempted traversal and absolute names.
4. Malicious untrusted contexts exceeding tree/string/node limits.
5. Overflow `UInt64`, nonfinite `Double`, date/data/decimal not silently coerced.
6. Request isolation under concurrency; no data leaked through globals or engine reuse.
7. Renderer operational failures never publish partial successful HTTP views.
8. Sandbox future file sources and ensure no ambient credentials, network or disk access.

**Release criterion:** source-backed security tests, threat analysis and explicit claim scope. Never advertise 'secure templates' in the abstract without specifying trust assumptions, permissions and output contexts.

## Pinned Vapor error middleware

Thrown render failures do not publish a View, but the application's error and
logging middleware own the resulting response. Vapor beta.4 can disclose host
error descriptions in Debug, even when Environment.production is selected:
Environment.isRelease follows compilation. Release hides ordinary error reasons,
while AbortError reasons/headers and DebuggableError reasons have distinct exposed
branches. Default error logging also receives error and User-Agent metadata.
Review these surfaces before public deployment. R1's actual HTTP probes and
test-only fixed-envelope middleware proposal are described in
`Documentation/Qualification/R1/HTTP_ERROR_REDACTION.md`; the adapter does not
install or silently choose that application policy.

Template declaration validation does not make runtime template lookup scalar-exact.
ASCII declarations can still alias non-ASCII spellings, including K/Kelvin sign.
Use trusted templates/selection values and exact caller validation at every dynamic
lookup boundary when selection affects authorization. ADR-004 keeps public release
policy pending maintainer sign-off.
