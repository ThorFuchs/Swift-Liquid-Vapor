// SPDX-License-Identifier: Apache-2.0
/// Root-selection guidance, NOT an engine-level strictness feature.
/// Does not guard any nested include/render lookup inside trusted templates.
public func exactAllowedRoot(_ candidate: String, allowed: [String]) -> String? {
    allowed.first { $0.utf8.elementsEqual(candidate.utf8) }
}
