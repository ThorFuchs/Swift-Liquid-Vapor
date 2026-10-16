# Host reference boundary — frozen R3 behavior, clarified in R4

`HostErrorPolicy.pipeline(reviewed:metadata:export:)` constructs a NEW complete, host-reviewed `Middlewares` stack for a fresh application before boot. It does not accept an application, preserve arbitrary preexisting middleware, or configure logging. The host explicitly assigns the returned stack. Do not transplant that assignment into an unknown preconfigured application. `withPolicyExample` demonstrates a fresh scoped application; its empty reviewed list is a greeting example, not a complete production auth deployment.

Vapor beta4 applies the first middleware outermost; the boundary is first, followed by the declared CORS/session/auth/CSRF/rate/tracing/error layers. Each host must select and audit its actual complete list and order. A wrapper cannot undo a raw logging side effect that already happened. The example is development-qualified reference construction, not a general production middleware product shipped by LiquidVapor.

Logging is separate: bind `HostErrorPolicy.logger()` around initialization, serving and shutdown. Its scoped NoOp handler drops **benign logs as well as private diagnostics**. The typed exporter is a finite vocabulary, with a dedicated isolated handler and no inherited metadata: generated request ID, numeric status and enum category only. It does not sanitize other logger instances, arbitrary sinks, direct writes or host callbacks. Critical audit retention/incident response needs an application-owned reviewed policy; suppression alone is insufficient. The adapter never bootstraps a global logger.

| Behavior | Explicit limitation |
| --- | --- |
| Trusted 200–299 | Passes through unchanged; no success-content scrubber |
| 400/401/403/404/413/415/429/503 | Fixed closed error envelope; selected typed metadata only |
| 401 | Finite fixed-example Basic/Bearer challenges, not arbitrary realms/schemes |
| 405 | Requires typed approved Allow methods, otherwise closed 500 |
| Retry/rate metadata | Bounded numeric values, never arbitrary inner headers |
| CORS | One fixed reviewed example origin; real configured preflight, not a general CORS deployment policy |
| HEAD | Status/headers retained, no entity on the wire |
| Redirects/unknown statuses | Closed 500; no arbitrary Location forwarding |
| Error Set-Cookie | Dropped; error session-cookie rotation unsupported |
| Cancellation | Terminal suspended-render cancellation, no partial View; host example selects 503, not a client-disconnect proof |

No raw Error/Abort reason, Request, principal, cookie, bearer value, arbitrary body/header bag or free-text audit metadata is exported by this policy. This describes the tested fixture and reviewed host composition, not arbitrary third-party middleware. Liquid remains raw HTML by default; text/html does not confer universal HTML/URL/script/XSS safety. Context-appropriate escaping and security review remain host/template responsibilities.

R4 changes only README prose and checkpoint tooling/dossier. Runtime example, adapter and tests are byte-frozen at R3; V1 explicitly requests host Debug/Release/ASan after documentation changes, so the new lane receipts are recorded separately. Root 62-test qualification remains historical R2.
