// SPDX-License-Identifier: Apache-2.0
import Liquid
import Testing

@testable import LiquidVapor

@Suite("Template admission edge cases")
struct TemplateAdversarialTests {
    @Test(arguments: ["", "a//b", "a/./b", "a/../b", "a\\b", "a\0b", "a/"])
    func rejectsUnsafeNames(name: String) {
        #expect(throws: (any Error).self) { try LiquidVaporTemplates([.init(name, "text")]) }
    }

    @Test func unicodeAmbiguityAndLookupLimitation() async throws {
        #expect(throws: LiquidVaporError.ambiguousTemplateAlias("e\u{301}")) {
            try LiquidVaporTemplates([.init("é", "one"), .init("e\u{301}", "two")])
        }
        // Pinned engine partial maps use Swift String keys. Document this alias
        // limitation; scalar-distinct partial lookup needs a reviewed upstream API.
        let bundle = try LiquidVaporTemplates([.init("é", "one")])
        #expect(try bundle.template(named: "e\u{301}").source == "one")
        let root = try LiquidTemplate("{% include 'e\u{301}' %}")
        #expect(try await LiquidEngine().render(root, templates: bundle.compiled) == "one")
    }

    @Test func finiteCountNameAndUnusedSourceBudgets() throws {
        #expect(try LiquidVaporTemplates([.init("a", "")], maxTemplates: 1, maxNameUTF8Bytes: 1).count == 1)
        #expect(throws: LiquidVaporError.tooManyTemplates) {
            try LiquidVaporTemplates([.init("a", ""), .init("b", "")], maxTemplates: 1)
        }
        #expect(throws: LiquidVaporError.templateNameCapacityExceeded) {
            try LiquidVaporTemplates([.init("é", "")], maxNameUTF8Bytes: 1)
        }
        #expect(throws: LiquidVaporError.templateSourceCapacityExceeded) {
            try LiquidVaporTemplates([.init("a", "a"), .init("unused", "12345")], limits: .init(sourceBytes: 10))
        }
    }

    @Test func strictByteIngestionAndEmptySource() throws {
        #expect(throws: (any Error).self) {
            try LiquidVaporTemplates([.init("bad", "{% if true %}")], syntaxMode: .strict)
        }
        #expect(throws: LiquidVaporError.invalidTemplateUTF8("bad")) {
            try LiquidVaporTemplates.Source("bad", utf8: [0xC3, 0x28])
        }
        let source = try LiquidVaporTemplates.Source("empty", utf8: [])
        #expect(try LiquidVaporTemplates([source]).template(named: "empty").source.isEmpty)
    }

    @Test func suffixIsFallbackAndBundleContainsEveryPartial() throws {
        let bundle = try LiquidVaporTemplates([.init("nested/a.liquid", "A"), .init("b", "B")])
        #expect(bundle.compiled.count == 2)
        #expect(try bundle.template(named: "nested/a").source == "A")
        #expect(throws: LiquidVaporError.templateNotFound("b.liquid")) { try bundle.template(named: "b.liquid") }
    }
}
