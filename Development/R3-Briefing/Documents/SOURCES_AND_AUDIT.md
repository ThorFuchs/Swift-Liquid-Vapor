# Primary Sources, Provenance and Independent Verification

## Uploaded R2 evidence (primary)

- File: `Swift-Liquid-Vapor-R2-Return-2026-10-16.zip`, SHA-256 `d958f276c7fd5f7b1bffc8654c2129dcc522a0b98eee56f7ed4871df6ae45d66`.
- ZIP CRC PASS; 814 top-level `MANIFEST.sha256` entries PASS, no extra entries.
- Full Git bundle verified: `codex/r2-release-policy` SHA `f9c85e8afcf81635eac1f8d26924dd8447c1e457`, tree `6b1896b68f532c1b75b9c35f0f2c07481acbb25f`; history includes R1 `f4e6578` and O0.5 `c1fea23`.
- R1→R2 `git diff --name-only` within `Sources/LiquidVapor`, `Package.swift`, and `Tests/LiquidVaporTests`: empty. Product and established original tests unchanged.
- 21 SHA-recorded root source/test/fixture inputs matched in the user-provided final native verification; the expected aggregate is `86d0aeae1e7db66c4650bd313e6c492a273814e8cbea77e4a0528200f4520b55`.
- Separate six-file host source/test snapshot is stored in `logs/R2/FINAL_NATIVE_VERIFICATION.json`.
- Pin lock SHA `96607a33c9927fbc73932604c86343a667dd5c5aabb6783778f93566cc39394e`; 31 packages.
- Native receipts from original return: root Debug/Release/ASan 62/62 (12 suites); host Debug/Release/ASan 5/5 (2 suites); 234 response vectors. TSan 0 tests, blocked at compile; remote/26.2 not executed.

## Source-grounded product API

- [`Swift-Liquid` ScalarKey.swift](https://github.com/ThorFuchs/Swift-Liquid/blob/fb81cf4ff01f1bf098ceb5fff65638b1271294e0/Sources/Liquid/Support/ScalarKey.swift) — exact UTF-8 identity already implemented for values.
- [`Swift-Liquid` TemplateLoader.swift](https://github.com/ThorFuchs/Swift-Liquid/blob/fb81cf4ff01f1bf098ceb5fff65638b1271294e0/Sources/Liquid/Support/TemplateLoader.swift) — uses `[String: ASTNode]` and `.liquid` fallback, source of partial-name canonical aliases.
- [`Swift-Liquid` LiquidEngine.swift](https://github.com/ThorFuchs/Swift-Liquid/blob/fb81cf4ff01f1bf098ceb5fff65638b1271294e0/Sources/Liquid/LiquidEngine.swift) — legacy `[String: LiquidTemplate]` overload, renderer loader bridge.
- [`Swift-Liquid` LiquidTemplateInspection.swift](https://github.com/ThorFuchs/Swift-Liquid/blob/fb81cf4ff01f1bf098ceb5fff65638b1271294e0/Sources/Liquid/LiquidTemplateInspection.swift) — exact UTF-8 inspection metadata, no evaluation.
- R2 `Development/R2-HostPolicy/Sources/R2HostPolicy/HostErrorPolicy.swift` — resets middleware, closed event JSON, default NoOp logger, all returned 4xx/5xx reconstruction.
- [Vapor 5 beta4 source](https://github.com/vapor/vapor/tree/88754c79b3bb298e2ff2765b092691aae8c757b1) — middleware chain, `ViewRenderer`, `ServiceConfiguration` authoritative for host proof.

## External standards/security documents (context, not execution evidence)

- [GitHub Actions Secure Use](https://docs.github.com/en/actions/reference/security/secure-use) — persistent self-hosted runner risks, secrets and untrusted code.
- [GitHub runner groups](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/manage-access) — selected repositories/workflows, protected refs.
- [GitHub self-hosted runner reference](https://docs.github.com/en/actions/reference/runners/self-hosted-runners) — ephemeral/JIT runner limitations and one-job behavior.

## Evidence limitations

No native Swift 6.4/Vapor 5 source was executed by this control-tower reviewer. R2 successes are supported by submitted logs and frozen source receipts, not repeated on a separate Mac. The standalone Swift reference probe supplied with the *new R3 packet* only demonstrates Swift Unicode equality/UTF-8 identity, not end-to-end template behavior. The new host-policy and upstream registry tests are **proposed and have not been executed**.
