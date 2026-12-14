// SPDX-License-Identifier: Apache-2.0
import Foundation
import LiquidVapor
import Vapor

struct Product: Encodable, Sendable {
    let name: String
    let price: String
    let tags: [String]
}

struct ProductsPage: Encodable, Sendable {
    let title: String
    let products: [Product]
}

@main
struct LiquidVaporExample {
    static func main() async throws {
        let port = Int(ProcessInfo.processInfo.environment["LIQUIDVAPOR_PORT"] ?? "8080") ?? 8080

        // Templates are read once at startup and parsed into an immutable bundle;
        // the adapter itself never reads files.
        let names = ["layout", "products", "product"]
        let sources = try names.map { name in
            LiquidVaporTemplates.Source(
                name, try String(contentsOfFile: "Templates/\(name).liquid", encoding: .utf8))
        }
        let templates = try LiquidVaporTemplates(sources)

        let app = try await Application.make(.development)
        app.http.server.configuration.hostname = "127.0.0.1"
        app.http.server.configuration.port = port
        app.views.use(.liquid(templates))
        app.get("health") { _ in "ok" }
        app.get("products") { request async throws -> View in
            let page = ProductsPage(title: "Products & prices", products: [
                .init(name: "Notebook", price: "4.90", tags: ["paper", "a5"]),
                .init(name: "<script>Pen</script>", price: "1.20", tags: []),
            ])
            return try await request.view.render("products", page)
        }
        try await app.execute()
        try await app.asyncShutdown()
    }
}
