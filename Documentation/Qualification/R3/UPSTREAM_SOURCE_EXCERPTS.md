# Pinned source excerpts and interpretation

Read-only source review at Vapor `88754c79b3bb298e2ff2765b092691aae8c757b1` and Swift-Liquid `fb81cf4ff01f1bf098ceb5fff65638b1271294e0`. Attribution: Vapor project (MIT), Swift-Liquid contributors (upstream license/notice ledger in R2). These brief excerpts support review, not a vendored implementation. Complete reviewed-file hashes and clean checkout proof are in the R3 logs.

Vapor `Sources/Vapor/Middleware/Middleware.swift:17`:

```swift
for middleware in reversed() {
    responder = middleware.makeResponder(chainingTo: responder)
}
```

`MiddlewareConfiguration.swift:42` constructs route logging then default error middleware. `DefaultResponder.swift:23–46` wraps both cached routes and the not-found responder. Application.swift's public ServiceConfiguration initializer has renderer/cache/responder/server/client/session fields and no middleware field; the application creates default middleware internally and exposes a pre-boot freezable property. Thus the host must explicitly declare/review its configuration after initialization. There is no safe source-level proof that a generic arbitrary pipeline can be retrofitted merely by inserting one wrapper.

Vapor `ErrorMiddleware.swift:46` copies Abort reason, headers and source and reports errors through the ambient logger. `RouteLoggingMiddleware.swift:21` emits the request method and decoded path. The new host example suppresses ambient messages through a lifecycle-scoped handler and exports only closed typed events. This is an explicit host trade-off, not selective string redaction. Native tests deliberately include the default serializer inside the outer boundary, so returned-error reconstruction is exercised against a real framework layer.

Swift-Liquid `Support/ScalarKey.swift:8`:

```swift
static func == (lhs: Self, rhs: Self) -> Bool { lhs.string.utf8.elementsEqual(rhs.string.utf8) }
```

`Support/TemplateLoader.swift:6` stores `[String: ASTNode]` and checks the base before literal `.liquid` suffix. Engine `perform` passes dictionary ASTs into that loader. Renderer+ControlFlow.swift's shared renderInclude checks literal first, then String context variable after lookup failure. Exact storage alone is insufficient if any bridge or later lookup reconstructs a canonical String dictionary. R3 stops at the separate source-pinned RFC.
