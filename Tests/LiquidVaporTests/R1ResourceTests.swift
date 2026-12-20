// SPDX-License-Identifier: Apache-2.0
#if canImport(Darwin)
import Darwin
#elseif canImport(Glibc)
import Glibc
#endif
import Foundation
import JSON
import Liquid
import LiquidVapor
import Testing

@Suite("R1 buffered retention and UTF-8 boundaries")
struct R1ResourceTests {
    struct Model: Encodable { let value: String }
    private func highWaterBytes() -> Int {
        var usage = rusage()
        #if canImport(Darwin)
        let who = RUSAGE_SELF
        #else
        let who = __rusage_who_t(RUSAGE_SELF.rawValue) // Glibc imports RUSAGE_SELF as an enum case.
        #endif
        #expect(getrusage(who, &usage) == 0)
        // Lifetime process peak, not live retained size. Darwin reports bytes, Linux kibibytes.
        #if canImport(Darwin)
        return Int(usage.ru_maxrss)
        #else
        return Int(usage.ru_maxrss) * 1024
        #endif
    }

    @Test func controlledBufferedWorkload() async throws {
        let before = highWaterBytes()
        let text = String(repeating: "é👋", count: 131_072) // 786432 UTF-8 bytes.
        let source = "{{ value }}"
        let templates = try LiquidVaporTemplates([.init("root", source)])
        let model = Model(value: text)
        let object = try LiquidVaporContextEncoder().encode(model)
        let engine = LiquidEngine()
        let output = try await engine.render(try templates.template(named: "root"), context: object, templates: templates.compiled)
        let view = try await LiquidVaporRenderer(engine: engine, templates: templates).render("root", model)
        #expect(Data(output.utf8) == view.bytes)
        #expect(view.bytes.count == text.utf8.count)
        let after = highWaterBytes()
        let record = ["model_value_utf8_bytes": text.utf8.count, "model_key_utf8_bytes": 5,
                      "source_utf8_bytes": source.utf8.count, "registry_plus_root_source_charge": source.utf8.count * 2,
                      "output_utf8_bytes": view.bytes.count, "process_lifetime_peak_before_bytes": before,
                      "process_lifetime_peak_after_bytes": after]
        print("R1_MEMORY " + String(decoding: try JSONEncoder().encode(record), as: UTF8.self))
        // These source, model, object, output String and View Data are deliberately live here.
        withExtendedLifetime((text, templates, model, object, output, view)) {}
    }

    @Test func exactUTF8AdmissionAndOutputLimits() async throws {
        let text = "é👋e\u{301}" // 9 UTF-8 bytes; four Unicode scalars are not the byte charge.
        let byteCount = text.utf8.count
        #expect(byteCount == 9)
        let source = "{{ value }}"
        let templates = try LiquidVaporTemplates([.init("root", source)])
        for delta in [-1, 0, 1] {
            var limits = JSONLimits.balanced
            limits[.stringBytes] = UInt64(byteCount + delta)
            let encoder = LiquidVaporContextEncoder(options: .init(limits: limits))
            if delta < 0 {
                #expect(throws: LiquidJSONError.self) { try encoder.encode(Model(value: text)) }
            } else {
                #expect(try encoder.encode(Model(value: text))["value"] == .string(text))
            }
            let renderer = LiquidVaporRenderer(engine: .init(limits: .init(outputBytes: byteCount + delta)), templates: templates)
            if delta < 0 {
                await #expect(throws: (any Error).self) { try await renderer.render("root", Model(value: text)) }
            } else {
                #expect(try await renderer.render("root", Model(value: text)).bytes == Data(text.utf8))
            }
            let sourceLimit = source.utf8.count * 2 + delta
            if delta < 0 {
                #expect(throws: LiquidVaporError.templateSourceCapacityExceeded) {
                    try LiquidVaporTemplates([.init("root", source)], limits: .init(sourceBytes: sourceLimit))
                }
            } else {
                #expect(try LiquidVaporTemplates([.init("root", source)], limits: .init(sourceBytes: sourceLimit)).count == 1)
            }
        }
    }
}
