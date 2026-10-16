// SPDX-License-Identifier: Apache-2.0
// Research-only Swift Unicode equality and exact-key map demonstration.
// Not a replacement for Swift-Liquid's loader; does not import Liquid/Vapor.

struct ScalarExactKey: Hashable, Sendable {
    let source: String
    init(_ source: String) { self.source = source }
    static func == (lhs: Self, rhs: Self) -> Bool {
        lhs.source.utf8.elementsEqual(rhs.source.utf8)
    }
    func hash(into hasher: inout Hasher) {
        for byte in source.utf8 { hasher.combine(byte) }
    }
}

@main struct ExactNameProbe {
    static func main() {
        let pairs: [(String, String, String)] = [
            ("composed/accent", "é", "e\u{301}"),
            ("kelvin/ascii", "K", "\u{212A}"),
        ]
        for (description, stored, lookup) in pairs {
            precondition(stored == lookup, "Expected canonical Swift String equality: \(description)")
            precondition(!stored.utf8.elementsEqual(lookup.utf8), "Expected distinct UTF-8 scalars")
            let swiftMap: [String: Int] = [stored: 1]
            precondition(swiftMap[lookup] == 1, "Swift dictionary should alias canonically equivalent keys")
            let exact: [ScalarExactKey: Int] = [ScalarExactKey(stored): 1, ScalarExactKey(lookup): 2]
            precondition(exact.count == 2, "Exact-key map should preserve both spellings")
            precondition(exact[ScalarExactKey(stored)] == 1)
            precondition(exact[ScalarExactKey(lookup)] == 2)
            precondition(Set([ScalarExactKey(stored), ScalarExactKey(lookup)]).count == 2)
            let lookedUpAbsent = [ScalarExactKey(stored): 1][ScalarExactKey(lookup)]
            precondition(lookedUpAbsent == nil, "Exact lookup must not canonicalize")
            print("PASS \(description): SwiftStringEquals=true scalarExactEquals=false legacyAlias=true exactMap=2")
        }
        let name = "card"
        let named: [ScalarExactKey: Int] = [ScalarExactKey(name + ".liquid"): 9]
        precondition(named[ScalarExactKey(name)] == nil)
        precondition(named[ScalarExactKey(name + ".liquid")] == 9)
        print("PASS suffix/fallback: exact base miss, explicit exact suffix hit")
        print("3 standalone reference checks PASS (not a native Liquid/Vapor conformance run)")
    }
}
