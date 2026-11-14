// SPDX-License-Identifier: Apache-2.0
import Foundation
import Liquid
import LiquidVapor

@main
struct RichConsumer {
    static func main() async throws {
        let descriptor = try LiquidSystemDescriptor([.init("title", .text("Public"))])
        let identity = try LiquidSystemPolicyIdentity(role: "fixture", bytes: [1], context: .htmlTextV1)
        let value: LiquidSystemValue = .decorated(.init(
            primary: .ordinary(.string("ordinary")), descriptor: descriptor,
            htmlText: .qualified("A &amp; B", identity)))
        let environment = try LiquidSystemEnvironment([.init("article", value)])
        let bundle = try LiquidVaporExactTemplates([
            .init("root", "{% assign caller = 'private' %}{% render 'partial' %}"),
            .init("partial.liquid", "{{ article.$descriptor.title }}|{{ article.$htmlText }}|{{ caller }}")
        ], extensionProfile: .closedSystemV1)
        let output = try await LiquidVaporExactRenderer(templates: bundle)
            .renderRich("root", environment: environment)
        guard output.data == Data("Public|A &amp; B|".utf8) else {
            throw ConsumerFailure.unexpectedOutput
        }
        print("RICH_PUBLIC_CONSUMER_OK")
    }

    private enum ConsumerFailure: Error { case unexpectedOutput }
}
