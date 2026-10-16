# Explicit host error policy proposal

The standalone `Development/R2-HostPolicy` SwiftPM example uses only public
`LiquidVapor` and `Vapor` APIs plus the existing graph's `Logging` and `HTTPTypes`
modules for its host-owned logger and status/header types. It adds no dependency
revision or private API import. The adapter, engine, public API,
root manifest and Liquid escaping are unchanged. Hosts intentionally invoke
`HostErrorPolicy.install` before serving and bind `HostErrorPolicy.logger()` over
the **entire application lifecycle**, as `withPolicyExample` demonstrates. No
process-global logging bootstrap/configuration is added.

The outer host boundary replaces both Vapor default route logging and error
middleware. Reviewed auth/session middleware goes inside it. It catches thrown
errors and also reconstructs already returned status >=400 responses, discarding
all original body/headers. It passes successful responses through unchanged.
It reads only an AbortError's numeric status, never its reason/headers/source.
Unknown types become generic 500 without inspecting or redacting description
strings. Closed categories, fixed public codes and a freshly generated UUID are
the only failure response/log inputs. It never trusts incoming correlation IDs.

| Input | Host response |
|---|---|
| Expected 400/401/403/404/413/415/429 | Same status, corresponding generic code |
| 401 | Fixed `WWW-Authenticate: Bearer realm="example"` |
| Typed render cancellation | 503 `cancelled`; no retry promise or partial View |
| Adapter admission, Liquid/host operational error, unknown status/5xx | 500 `internal_error` |
| Already serialized error response | Same allowlisted classification, entirely rebuilt |
| Successful View | Unchanged bytes/media type, including raw Liquid HTML |

All failures use JSON, `Cache-Control: no-store`, a generated `X-Request-ID`, and
no copied host headers. The typed exported event has exactly category, numeric
status and generated UUID. The ambient framework logger is a scoped no-op sink;
only the separate typed event sink exports policy failures. This intentionally
trades arbitrary framework diagnostics for confidentiality. No unrestricted
`Error`/Request/metadata bag is offered to that exporter. The host must review its
own filters, custom loggers, metrics, tracing, proxies and exporter implementation:
arbitrary trusted host code can independently perform I/O. No guarantee is made
for client-disconnect propagation or streaming responses.

Native vectors explicitly exercise 401/403/404 and 500/503. The implemented
400/413/415/429 branches are source-reviewed and compile-checked, without separate
runtime vectors in this wave. No broader HTTP-status compatibility is certified.

The example's fixed Bearer realm and generic codes are a **proposed host contract**.
An application requiring other challenges, Allow/Retry-After/CORS headers or
custom status semantics must explicitly allowlist safe values and rerun its
tests. The example drops those optional/dynamic headers instead of reflecting
untrusted metadata. Status 405 is intentionally outside this generic contract:
correct Allow metadata needs reviewed route-specific host knowledge. It becomes
an unclassified 500 here. This example does not promise preservation of every
possible framework 4xx. It is not silently adopted as a library default.

Native tests cover Debug and Release × development/testing/production; 24 routed
failures plus unknown-route 404 and actual framework `auth.require` 401 per
environment, random Unicode synthetic
sentinels in Authorization/Cookie/User-Agent, principal/session/model/error JSON,
host Abort reasons/headers, returned JSON failures and spoofed correlation IDs.
They verify exact status, media, body fields, header exclusion, typed event schema
and matching fresh IDs. Extra tests qualify a truly suspended filter cancelled
before View publication, 17 overlapping TCP operations (16 exact successes and
one safe failure), raw/escaped bytes and public-example lifecycle. Execution
results and any harness repairs are separately recorded in TEST_REPORT and logs.

Default Vapor is not certified confidential by `.production`; R1's actual
disclosure probes remain intact. The new boundary uses structural exclusion,
not a blacklist of known error strings or an HTML escaping wrapper. Raw Liquid
output remains raw; `| escape` is opt-in for HTML-visible data and is not a
general JavaScript/CSS/URL-context safety mechanism. Host adoption and production
security approval remain **PENDING**.
