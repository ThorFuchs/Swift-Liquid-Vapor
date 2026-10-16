# Native Vapor and HTTP results — 2026-10-16

**PASS in full native Debug and Release: 57 tests / 9 suites each.**
The initial untouched full suite also passed 53/53 before the new HTTP fixtures
were added. The actual LiquidVaporRenderer conformance compiled against the frozen
Vapor module. `nm` and swift-demangle captured the real Release object's witness
table and witnesses for `for(Request) -> any ViewRenderer` and generic
`render(_: Encodable) async throws -> View`; see native-protocol-witness.*.
No signature shim or substitute View was used.

| Case | Executed assertion / outcome |
|---|---|
| `.provided(renderer)` / `withApp` | Actual application initialization, renderer selection and route lifecycle passed |
| `/hello` | 200, semantic media type `.html`, exact Data bytes for `<p>Hello &lt;Ada&gt;!</p>` |
| `/unicode` over localhost TCP | 200, `.html`, suffix lookup; exact composed/decomposed Unicode and emoji bytes preserved |
| Raw plus explicit escape | `<b>…&</b>` remains raw in the first segment; second segment exactly matches Liquid escape output |
| Concurrent in-memory HTTP | 17 operations overlap inside one engine/filter barrier: 16 exact independent successful bodies plus one host error with status 500 |
| Concurrent live localhost TCP | Same 17-operation barrier and results through actual sockets, ephemeral port 0 binding |
| Secret isolation | Real authorization/header/cookie inputs, authenticated Principal and Session data are verified present before rendering; 12 undefined template probes stay empty; no `private-` sentinel appears in any result body |
| Failure routes | 13 observed 500 responses: missing root, strict filter, missing partial, thrown host error, cancellation, overflow, nonfinite, Date, Data, Decimal, array root, native source and output limits |
| Direct operational errors | Native host/filter/limit categories remain terminal; exact host exception and CancellationError expectations passed |
| Early cancellation | A cancelled task never enters the host encoder that would throw a distinct error |
| Late cancellation | Actual Liquid output is formed and checked, then cancellation is raised before the shared production String-to-View finalizer publishes a View |
| Core regression | All original 39 core tests remain green inside both full runs; old core sanitizer receipts still match their source files |

The concurrent fixture shares one immutable renderer, engine and compiled root per
case. A bounded actor barrier records maximumOverlap == 17. The live client's
HTTP/1.1 connection limit is set to 32 so its default limit of 8 cannot serialize
requests before that barrier. This is fixture transport configuration, not adapter
request projection or cache behavior. Each handler passes only User.name as its
explicit Encodable context; the renderer never reads the Request. Scoped live
VaporTesting servers and clients shut down with the test; no standalone HTTP server
or executable product is introduced.

Exact expected byte hex and SHA-256 values are in http-assertion-fixtures.json,
with the tested source fixtures. Successful response bytes are compared as Data,
not Swift canonical-equivalent String equality. Content type is asserted through
Vapor's `.html` media type; raw wire header spelling is not independently captured.
Error body bytes/media types are not asserted. Status 500 is an observed Vapor
mapping, not an adapter-generated response or assumed Vapor 4 behavior.

Cancellation of the HTTP failure route uses a child render task so the in-memory
client's caller is not cancelled. It proves terminal render cancellation and the
native error response; it is not a client-disconnect/transport-stream-cancellation
qualification. The post-output test controls the boundary after the actual Liquid
String exists. The additional check after Data creation remains in production;
no deterministic race during the Data copy is claimed.

The contract is buffered UTF-8 HTML. Arbitrary content-type negotiation, custom
stream failures and partially streamed responses are outside this adapter's
current API and are not qualified. No streaming implementation, implicit HTML
safety class, loader or request-projection feature was added.
