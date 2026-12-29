# Getting started

Add the package, load your templates and render them from a route.

## Add the package

```swift
// Package.swift
.package(url: "https://github.com/ThorFuchs/Swift-Liquid-Vapor.git", from: "2.0.0-beta.1"),

// target dependencies
.product(name: "LiquidVapor", package: "Swift-Liquid-Vapor"),
```

For Vapor 4, use `from: "1.1.0"`.

## Load templates

The adapter never reads files. Read them yourself once, at startup:

```swift
let templates = try LiquidVaporTemplates(["products", "product"].map { name in
    .init(name, try String(contentsOfFile: "Templates/\(name).liquid", encoding: .utf8))
})
```

The same set serves the template you render and every `render` and `include` tag. Syntax errors, duplicate names and too much template text fail here, not on the first request.

## Render

```swift
struct Page: Encodable, Sendable {
    let title: String
}

let app = try Application(services: .init(
    viewRenderer: .provided(LiquidVaporRenderer(templates: templates))))

app.get { request async throws -> View in
    try await app.viewRenderer.for(request).render("products", Page(title: "Products"))
}
```

The model must encode as an object. Integers must fit `Int64`, and a number that isn't finite is an error. Dates become ISO 8601 text, which Liquid's `date` filter reads. Pass your own ``LiquidVaporContextEncoder`` to change limits, dates or numbers. If you already have a `LiquidObject`, call ``LiquidVaporRenderer/renderLiquid(_:context:)``.

## Request data

Templates see only what you pass. Headers, cookies and sessions never reach a template unless your route puts them into the model.

## Errors

A missing template, a Liquid runtime error, an exceeded limit or a model that can't be converted throws. A failed render never sends part of a page.
