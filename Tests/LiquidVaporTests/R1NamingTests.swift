// SPDX-License-Identifier: Apache-2.0
import Foundation
import Liquid
import LiquidVapor
import Testing

@Suite("R1 runtime template-name identity")
struct R1NamingTests {
    struct Selection: Encodable { let selected: String }

    @Test func runtimeAliasesAcrossRootIncludeAndRender() async throws {
        for (declared, alias) in [("é", "e\u{301}"), ("K", "\u{212A}")] {
            #expect(!declared.utf8.elementsEqual(alias.utf8))
            #expect(declared == alias)
            for suffix in ["", ".liquid"] {
                let bundle = try LiquidVaporTemplates([
                    .init(declared + suffix, "chosen"),
                    .init("literal", "{% include '" + alias + "' %}"),
                    .init("dynamic", "{% include selected %}"),
                    .init("isolated", "{% render '" + alias + "' %}"),
                ])
                let renderer = LiquidVaporRenderer(templates: bundle)
                for root in [alias, "literal", "dynamic", "isolated"] {
                    let view = try await renderer.render(root, Selection(selected: alias))
                    #expect(view.bytes == Data("chosen".utf8))
                    let record: [String: String] = [
                        "declared": declared + suffix, "lookup": alias, "root": root,
                        "declared_utf8": Data((declared + suffix).utf8).base64EncodedString(),
                        "lookup_utf8": Data(alias.utf8).base64EncodedString(),
                        "output_utf8": view.bytes.base64EncodedString(),
                    ]
                    print("R1_UNICODE " + String(decoding: try JSONEncoder().encode(record), as: UTF8.self))
                }
            }
            #expect(throws: LiquidVaporError.ambiguousTemplateAlias(alias)) {
                try LiquidVaporTemplates([.init(declared, "first"), .init(alias, "second")])
            }
        }
    }

    @Test func nativeSuffixPrecedenceAndCaseRemainUnchanged() async throws {
        let engine = LiquidEngine()
        let partials = ["part": try LiquidTemplate("exact"), "part.liquid": try LiquidTemplate("suffix")]
        for tag in ["include", "render"] {
            let output = try await engine.render(template: "{% " + tag + " 'part' %}",
                                                 templates: partials.mapValues(\.source))
            #expect(Data(output.utf8) == Data("exact".utf8))
            let fallback = try await engine.render(template: "{% " + tag + " 'part' %}",
                                                   templates: ["part.liquid": "suffix"])
            #expect(Data(fallback.utf8) == Data("suffix".utf8))
        }
        #expect(throws: LiquidVaporError.ambiguousTemplateAlias("part.liquid")) {
            try LiquidVaporTemplates([.init("part", "exact"), .init("part.liquid", "suffix")])
        }
        let cases = try LiquidVaporTemplates([.init("K", "upper"), .init("k", "lower"), .init("%2e%2e", "literal")])
        #expect(try cases.template(named: "K").source == "upper")
        #expect(try cases.template(named: "k").source == "lower")
        #expect(try cases.template(named: "%2e%2e").source == "literal")
        for invalid in ["../private", "/private", "a\\b", "a\0b", "a//b", "a/./b"] {
            #expect(throws: LiquidVaporError.invalidTemplateName(invalid)) { try cases.template(named: invalid) }
        }
        #expect(throws: LiquidVaporError.templateNotFound("missing")) { try cases.template(named: "missing") }
    }
}
