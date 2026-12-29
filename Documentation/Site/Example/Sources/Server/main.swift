import Foundation
import LiquidVapor
import Vapor

struct Product: Encodable, Sendable {
    let name: String
    let price: Double
}

struct ProductPage: Encodable, Sendable {
    let title: String
    let products: [Product]
}

// You read the files. The templates are parsed once, before the server starts.
let templates = try LiquidVaporTemplates(["products", "product"].map { name in
    .init(name, try String(contentsOfFile: "Templates/\(name).liquid", encoding: .utf8))
})
let renderer = LiquidVaporRenderer(templates: templates)

let port = CommandLine.arguments.dropFirst().first.flatMap(Int.init) ?? 8080
let app = try Application(
    configuration: .init(address: .hostname("127.0.0.1", port: port)),
    services: .init(viewRenderer: .provided(renderer)))

app.get { request async throws -> View in
    let page = ProductPage(title: "Tea & cake", products: [
        Product(name: "Green tea", price: 4.5),
        Product(name: "Lemon <cake>", price: 3.25),
    ])
    return try await app.viewRenderer.for(request).render("products", page)
}
app.get("typo") { request async throws -> View in
    try await app.viewRenderer.for(request).render("prodcuts", [String: String]())
}
try await app.run()
