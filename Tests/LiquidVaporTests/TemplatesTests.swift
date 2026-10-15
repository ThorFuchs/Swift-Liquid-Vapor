import Liquid
// SPDX-License-Identifier: Apache-2.0
import Testing

@testable import LiquidVapor

@Suite("Immutable template admission")
struct TemplatesTests {
    @Test func namedLookupAndSuffix() throws {
        let bundle = try LiquidVaporTemplates([.init("hello.liquid", "Hi {{ name }}")])
        #expect(bundle.count == 1)
        #expect(try bundle.template(named: "hello").source == "Hi {{ name }}")
    }

    @Test func rejectsDirectoryTraversalAndAbsoluteNames() {
        #expect(throws: LiquidVaporError.invalidTemplateName("../secrets")) {
            try LiquidVaporTemplates([.init("../secrets", "oops")])
        }
        #expect(throws: LiquidVaporError.invalidTemplateName("/etc/passwd")) {
            try LiquidVaporTemplates([.init("/etc/passwd", "oops")])
        }
    }

    @Test func rejectsDuplicateAndAliasNames() {
        #expect(throws: LiquidVaporError.duplicateTemplateName("a")) {
            try LiquidVaporTemplates([.init("a", "1"), .init("a", "2")])
        }
        #expect(throws: LiquidVaporError.ambiguousTemplateAlias("a.liquid")) {
            try LiquidVaporTemplates([.init("a", "1"), .init("a.liquid", "2")])
        }
    }

    @Test func sourceCapacityAccountsRootAndWholeRegistry() throws {
        // Two 4-byte texts consume 8 bytes of partial registry plus 4 bytes root.
        let exact = LiquidLimits(sourceBytes: 12)
        #expect(try LiquidVaporTemplates([.init("a", "four"), .init("b", "five")], limits: exact).count == 2)
        #expect(throws: LiquidVaporError.templateSourceCapacityExceeded) {
            try LiquidVaporTemplates([.init("a", "four"), .init("b", "five")], limits: .init(sourceBytes: 11))
        }
    }

    @Test func missingNameHasTypedFailure() throws {
        let bundle = try LiquidVaporTemplates([.init("exists", "Hello")])
        #expect(throws: LiquidVaporError.templateNotFound("missing")) {
            try bundle.template(named: "missing")
        }
    }
}
