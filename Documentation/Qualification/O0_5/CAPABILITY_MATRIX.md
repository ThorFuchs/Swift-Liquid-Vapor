# Capability and deferral matrix — 2026-10-16

| Capability | Evidence / status |
|---|---|
| Full real package graph | PASS with explicit compatible SwiftPM selection; genuine 31-pin lock |
| Native Swift 6.4 Debug / Release | PASS, strict concurrency / root warnings as errors; same final shipping inputs |
| Actual ViewRenderer witnesses | PASS, compile, runtime existential calls and real object symbols |
| Public application example | PASS, independent consumer with only LiquidVapor/Vapor imports |
| ServiceConfiguration / withApp / HTTP | PASS, in-memory and actual localhost sockets |
| 16 successful independent requests + one host failure | PASS in each transport, measured 17 overlapping filter operations |
| Header/cookie/auth/session privacy | PASS for populated synthetic sentinels and explicit-context fixtures |
| Raw / escape / UTF-8 / suffix / include-render scope | PASS, real pinned Liquid and native Vapor tests |
| Admission / native errors / cancellation | PASS for checked conversion, operational failures and tested publication boundaries |
| Existing core regression and sanitizer receipts | Preserved 39/39 Debug/Release/ASan/TSan, eight core files unchanged; core also passes within both 57-test native suites |
| Full Vapor ASan / TSan | DEFERRED, not executed; measured disk pressure |
| Name declaration collision rejection | Existing native core PASS |
| Scalar-exact partial lookup | UNSUPPORTED by pinned dictionary boundary; canonical aliasing remains observable; final release policy DEFERRED in ADR-004 |
| Unified cumulative ledger / adapter peak RSS | NOT QUALIFIED; separate finite budgets and overlapping representations disclosed |
| macOS 26.2 runtime minimum | Declared, not runtime-tested at that floor; host is macOS 27.0 arm64 |
| Linux / other platforms / remote CI | DEFERRED |
| Decoder / LiquidCodable / loader / cache / hot reload / custom tags / request projection | Not introduced or qualified in this wave |
| Arbitrary HTTP streams / disconnect timing / unknown content-type behavior | Outside buffered View contract; not qualified |
| Production publication / attribution approval | Maintainer decisions pending; no merge/tag/push/release |

Compiler flags are requested explicitly in each receipt. Root adapter/test/consumer
targets use warnings as errors. SwiftPM's default suppression of dependency warnings
is visible in verbose commands; it was not added as a workaround. Native Swift 6
checking and SDK validation stay enabled. No performance or whole-host-exclusive
claim follows from these correctness tests.
