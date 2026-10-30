// SPDX-License-Identifier: Apache-2.0
import LiquidVapor

// Compile-only public-client regression: preserve exhaustive switches written
// against the pre-rich adapter's error cases.
func checkLegacyErrorSwitch(_ error: LiquidVaporError) {
    switch error {
    case .emptyTemplateName: break
    case .invalidTemplateName: break
    case .duplicateTemplateName: break
    case .ambiguousTemplateAlias: break
    case .templateNotFound: break
    case .tooManyTemplates: break
    case .templateSourceCapacityExceeded: break
    case .templateNameCapacityExceeded: break
    case .invalidTemplateUTF8: break
    case .invalidEncodingConfiguration: break
    case .modelNotKeyed: break
    case .invalidContainer: break
    case .duplicateModelKey: break
    case .unsupportedModelType: break
    case .modelNumberOutOfRange: break
    case .nonfiniteModelNumber: break
    case .modelValueCapacityExceeded: break
    case .modelDepthExceeded: break
    case .modelStringCapacityExceeded: break
    case .modelEncodedNothing: break
    }
}
