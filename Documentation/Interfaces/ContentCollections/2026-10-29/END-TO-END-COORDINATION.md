# Content–Liquid–Vapor integration checkpoint

29 October 2026. This is a coordination snapshot and test plan, not an
end-to-end qualification or a dependency-upgrade decision. Historical interface
responses under `2026-10-23` describe the source available at that time; they
are preserved as historical evidence rather than rewritten as current status.

## Source identities and reached scope

- Vapor local baseline: `d64691cc8625c0599cc614ab849894815ca85782`.
  `Package.swift` still selects Liquid `fb81cf4ff01f1bf098ceb5fff65638b1271294e0`
  and Vapor `88754c79b3bb298e2ff2765b092691aae8c757b1`. The genuine 31-pin
  `Package.resolved` hashes to
  `96607a33c9927fbc73932604c86343a667dd5c5aabb6783778f93566cc39394e`.
- Liquid rich candidate: `902ecadadf9bca20adc5b496ddec47f058e016a3`, tree
  `52f2e8555464996ab616be71038661837375a1c2`, isolated local branch. The
  owner reports native Debug/Release, safety, pinned-reference and documentation
  qualification; its evidence inventory contains 1,725 hash-verified entries.
  Vapor independently passed 22 focused public-consumer assertions on a frozen
  copy. This candidate is not the adapter's selected dependency. The Liquid
  owner is continuing other conformance work; any successor must be identified
  and qualified separately.
- Content inspection: local checkout was at `4df69ee2a7f5f9cf92d12dff1fde4c83a2d0a0f7` on
  `codex/exposure-request-admission` at the time of this snapshot. Request-shape
  admission and publicly readable `PreparedContentExposure` / `ContentPublicationMap`
  declarations exist; their package-scoped constructors and resident lifetimes do
  not establish that a real public exposure or publication issuer is available.
  The Content owner is qualifying that slice and must report the precise final
  commit and executable issuer/owner APIs before use. Its owner handoff
  identifies the P01 authored-schema producer as the next independent step;
  request admission is not exposure issuance. The first genuine Content spine
  can omit optional publication/media while retaining all required plan sections.

## Agreed boundary

A missing descriptor is a typed terminal unavailability, distinct from an
admitted empty descriptor. Policy identity uses bounded opaque exact bytes and a
closed versioned context; its construction does not attest provenance or safe
placement. Explicit `.$value` and custom-filter input boundaries recursively
strip decorations. Ordinary selection and pass-through preserve admitted
selected children.

Liquid candidate APIs include `LiquidSystemEnvironment`,
`LiquidSystemDescriptor`, `LiquidSystemPolicyIdentity`, `LiquidSystemError`,
`LiquidExtensionProfile.closedSystemV1`, the parsed-root throwing
`LiquidEngine.render(_:environment:registry:)`, and profile-aware exact registry
dependency inspection. These are real candidate APIs, not APIs in Vapor's
currently selected released Liquid revision. The original ordinary
`ViewRenderer.render` and `renderLiquid` routes remain in place.

## Work required before the full test

1. **Liquid owner:** provide a selected immutable qualified source and a public
   API inventory, including profile and exact-name behavior, terminal errors,
   cancellation, per-invocation capacities and remaining propagation gaps. Do
   not imply its opaque identity verifies Content's issuer or output placement.
2. **Content owner:** expose an actual supported path from accepted generation
   and read/pin ownership to a prepared exposure, its report and retained
   projection regions. For publication cases, provide a genuinely issued map,
   resource/media receipts and retention/retirement authority. Confirm the
   descriptor presence and omission-status mapping, declared type vocabulary,
   complete policy identity and shared-ancestor accounting. A public struct or
   test-only fabricated handle is insufficient.
3. **Maintainer decision:** explicitly select an immutable Liquid source and
   authorize the separate adapter dependency migration before changing
   `Package.swift` or its lock. Compare every generated pin; preserve the
   current lock and any failures. A local candidate or a test result alone is
   not authority to repin.
4. **Vapor owner:** after that decision, implement the separately reviewed
   additive exact root/partial bundle and typed throwing rich service. Preserve
   the ordinary Encodable and `LiquidObject` paths, use Vapor 5 service
   configuration, and requalify actual builds and HTTP behavior. The host must
   choose a complete reviewed middleware/sink policy, bind a fixed clock,
   exact templates and placement, and retain the real Content owners for the
   supported response lifetime. Explain the separate Content, encoder and Liquid
   budgets; do not claim a shared ledger, RSS bound or disconnect guarantee.

## Proposed staged executable checks

Each stage records commit/tree, all package pins and lock hashes, compiler/SDK,
exact commands, exit status, logs and fixture hashes. A stage may pass only its
own scope; no synthetic stage promotes the final Content gate.

- **Core:** public-only consumer parses root and every partial under matching
  explicit profiles, inspects the root and each supplied partial as a root,
  renders through the exact registry, and tests literal/missing/suffix names,
  terminal typed errors, cancellation, finite caps and child/stripping semantics.
  Graph inspection is lexical and does not prove field or HTML placement safety.
- **Adapter:** with an approved candidate and generated lock, test exact root
  identity and partial lookup; preserve ordinary APIs and test concurrent
  request isolation. Compare completed UTF-8 bytes against the existing
  `representation-output-v1.json` expectations: qualified text/fragment bytes
  are emitted once at reviewed text-node/DIV-flow sites. Unsupported placements
  must be refused by host policy, not silently escaped or normalized.
- **Host TCP:** start a real Vapor 5 application and send actual HTTP requests.
  Test normal response, closed redacted failures, unavailable properties,
  cancellation and bounded output, with no successful partial response or secret
  in body, headers or approved event sink. Distinguish task cancellation from an
  observed network disconnect and distinguish a returned View from response
  completion. The production host must explicitly choose its middleware order.
- **Content end to end:** the public consumer obtains an actual accepted
  generation and prepared exposure using real owner APIs, projects the supplied
  representations, renders and serves them while retaining their actual leases,
  and verifies failure/cancellation and release behavior. If publication is in
  scope, exercise a real issued publication map and verified resource responses,
  including authorization and lifetime/retirement. Never construct substitute
  accepted handles just to pass this gate.

Until all required producer and host paths exist and a real public consumer
executes them, **CONTENT_END_TO_END: BLOCKED**. CI, independent conformance,
sanitizer/platform, performance, legal and release decisions remain separate.
No push, merge, tag or publication is authorized by this checkpoint.

## Update: 30 October — authored atomic-root schema

The Content owner subsequently qualified the bounded authored-schema producer
at `8b06e130b3caa9496e4c2aecc42b9b2328e349d8`, tree
`7154686f491789a0ec5b88661f50d8ea2fef7275`. Its public
`ContentSchemaCompiler.compile(_:)` returns a `ContentCompiledSchema`, whose
`evaluate(_:)` returns a bounded `ContentSchemaEvaluation`. It uses the actual
JSONSchema reporting calls and accepts only the explicitly documented atomic-root
profile. The owner reports 11 Schema tests, 100 Core regressions, public consumer
and constructor-control passes; these counts have not been independently rerun
by the Vapor owner.

This is real progress toward the schema prerequisite, not an accepted Content
generation, schema identity, descriptor issuer, prepared exposure, read scope
or publication map. The Content owner is advancing schema identity and
descriptor evidence next. The Vapor source and 31-pin lock remain unchanged.
Liquid's separately qualified rich candidate and later conformance work remain
separate source histories until the owner provides a deliberately selected,
qualified integration candidate and the maintainer authorizes a pin migration.

Liquid owner ancestry check: the rich candidate `902ecadadf9bca20adc5b496ddec47f058e016a3`
and separately qualified conformance candidate `83731f0325e4c204a3805fec12a9bd6685b11cec`
(tree `c598db5973099c8b70077362005ad29dc0bf8229`) are separate descendants of
`329b171ee81aef67ae9cc95172c1ce4d6f9b947e`. The rich candidate does not include
the later conformance fixes. A combined source requires a separate authorized
integration and fresh source-matched qualification; neither branch is implicitly
selected as a new adapter pin. The independent conformance gate remains failing.

## Update: local rich adapter qualification

After the preceding historical checkpoint, the owner explicitly authorized
local adapter integration against Liquid `902ecad`; the separate conformance
branch was not incorporated. The local branch now has exact templates and a
typed rich render route. Before the later public-error-enum compatibility fix,
full Debug, default-engine Release, and full default-engine Debug ASan each
passed 69 tests. After the public-error-enum fix, the standalone 31-pin adapter
again passed 69/69 in Debug, Release and ASan; the 33-pin combined-graph lanes
still predate the fix. The separate public
SwiftPM consumer built and ran using a seeded, locally mirrored 31-pin graph.
The deprecated native-engine Release cancellation abort remains separately
recorded. A current-toolchain one-pin TSan check still fails during Collections
compilation before tests. See the local qualification status and receipts for
scope, source identities and earlier failures.

The consumer above uses a generic resident environment; it does not obtain an
accepted Content generation, prepared exposure or issued publication map.
Those producer APIs and lifetimes remain the prerequisite for the real
Content-to-Vapor end-to-end gate. Local candidate selection is not publication
approval or evidence of externally reachable dependency revisions.

An isolated Content/Vapor SwiftPM graph probe subsequently resolved using local
mirrors, but selected dependency revisions that differ from the separately
qualified owner locks. See [the integration check](OWNER-INTEGRATION-CHECK-2026-10-30.md)
for the exact snapshot, pin comparison and unresolved projection/ownership
boundaries. Its temporary lock is not an adopted integration graph.
