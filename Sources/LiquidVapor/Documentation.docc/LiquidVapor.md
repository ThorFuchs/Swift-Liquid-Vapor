# ``LiquidVapor``

Shopify Liquid templates as Vapor 5 views, built on Swift-Liquid.

## Overview

`LiquidVapor` is a view renderer for Vapor. You pass the text of your templates once, when the application starts. Your routes then call `render`, as with any other renderer.

```swift
let renderer = LiquidVaporRenderer(templates: try LiquidVaporTemplates([
    .init("home", "<h1>{{ title | escape }}</h1>")
]))
let app = try Application(services: .init(viewRenderer: .provided(renderer)))
```

Output, filters, numbers and errors are Swift-Liquid's. Liquid doesn't escape output on its own: use `| escape` for every value that isn't trusted HTML.

## Topics

### Essentials

- <doc:GettingStarted>
- ``LiquidVaporRenderer``
- ``LiquidVaporTemplates``

### Data for templates

- ``LiquidVaporContextEncoder``

### Exact template names

- ``LiquidVaporExactTemplates``
- ``LiquidVaporExactRenderer``

### Errors

- ``LiquidVaporError``
- ``LiquidVaporExactError``
