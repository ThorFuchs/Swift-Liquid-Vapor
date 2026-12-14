// SPDX-License-Identifier: Apache-2.0
import Foundation
import Liquid
import LiquidVapor
import Testing

@Suite("Swift-Liquid 2.0 adapter compatibility")
struct Liquid2CompatibilityTests {
    @Test func exactRegistryKeepsLiteralFirstInclude() async throws {
        let bundle = try LiquidVaporExactTemplates([
            .init("root", "{% include target %}"),
            .init("target.liquid", "literal"),
            .init("actual.liquid", "dynamic")
        ])
        let view = try await LiquidVaporExactRenderer(templates: bundle)
            .renderLiquid("root", context: ["target": "actual"])
        #expect(view.bytes == Data("literal".utf8))
    }

    @Test func ordinaryParsedBundleEvaluatesDynamicIncludeName() async throws {
        let bundle = try LiquidVaporTemplates([
            .init("root", "{% include target %}"),
            .init("target.liquid", "literal"),
            .init("actual.liquid", "dynamic")
        ])
        let view = try await LiquidVaporRenderer(templates: bundle)
            .renderLiquid("root", context: ["target": "actual"])
        #expect(view.bytes == Data("dynamic".utf8))
    }

    @Test func includeInsideRenderSubtreeFailsWithoutPartialView() async throws {
        let bundle = try LiquidVaporExactTemplates([
            .init("root", "before{% render 'outer' %}after"),
            .init("outer", "outer{% include 'inner' %}"),
            .init("inner", "inner")
        ])
        await #expect(throws: (any Error).self) {
            try await LiquidVaporExactRenderer(templates: bundle)
                .renderLiquid("root", context: [:])
        }
    }

    @Test func explicitReferenceTimeControlsRichOutput() async throws {
        let bundle = try LiquidVaporExactTemplates([
            .init("root", "{{ 'now' | date: '%s' }}")
        ], extensionProfile: .closedSystemV1)
        let renderer = LiquidVaporExactRenderer(
            engine: .init(referenceTime: Date(timeIntervalSince1970: 1_007_044_400)),
            templates: bundle)
        let view = try await renderer.renderRich("root", environment: LiquidSystemEnvironment([]))
        #expect(view.bytes == Data("1007044400".utf8))
    }
}
