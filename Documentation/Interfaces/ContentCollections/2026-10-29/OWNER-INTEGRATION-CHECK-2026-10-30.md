# Content–Liquid–Vapor integration check — 30 October 2026

This is a source inspection and isolated graph diagnostic, not an end-to-end
qualification or permission to adopt another dependency graph. The Vapor worktree
is `codex/rich-environment-adapter` on base `d64691cc8625c0599cc614ab849894815ca85782`,
with local changes and Liquid `902ecadadf9bca20adc5b496ddec47f058e016a3`. The
Content source inspected was an archive of commit
`9ab06b178624944e79e052fc49ba5d2c47842715`, tree
`3d9fadec274f66c7b424147b1981f3d55fac4a84`; it is not an assertion that the
Content owner's live branch has remained at that commit.

The Content owner subsequently reported local commit `ceae969be75b2f43f2905d25bd199fc1d6b7f725`:
its private root-annotation wire slice passed 38 Schema and 140 Storage tests in
that owner's environment. The owner states that it does not issue a descriptor,
artifact, seal or read scope; a fresh public consumer was not run for that slice.
That later result is not part of the graph snapshot below.

The owner later reported private Schema-to-Storage evidence handoff commit
`dfd9686210170033786dfdee17d80035a9c47ec0`: 42 Schema and 104 Core tests passed
on the owner's Mac arm64 Debug lane. This binds real root Schema evidence to a
Storage row operation with invocation and ledger checks, but does not issue an
accepted descriptor or artifact. The actual Compiler build remains blocked by
the Acquisition T08 scaffold guard; the Compiler guard also remains. The
reported handoff is not part of the archived graph snapshot or its test counts.

## Source-bound integration surfaces

| Boundary | Currently observable public surface | Remaining owner work |
| --- | --- | --- |
| Producer ownership | `PreparedContentExposure` exposes its generation, bindings and report; its verified constructor is package-scoped. `SealedContentGeneration` and `ContentPublicationMap` likewise have package-scoped issuing constructors. | Content must identify and qualify the real public issuance/read path and retain the actual pin/lease through host response completion. Public value types alone do not issue accepted handles. |
| Values and descendants | `PreparedContentBinding.Selection` exposes a value, records or view; `ContentValue` exposes its address, JSON value and child traversal. | The integration owner must project real values recursively and match descriptor and representation owners to exact addresses, including array children and omitted selections. |
| Descriptors | A binding exposes descriptors; its exposure report exposes descriptor admission and per-field status. | Map admitted empty descriptors separately from unavailable descriptors and retain omission facts; do not infer hidden or undetermined fields from the JSON instance. |
| Representations | Qualified prepared representations expose text, owner, context and receipt. The report also records availability. | Map text and availability to the matching Liquid resident slot exactly once. The host must authorize placement and retain the real owner; Liquid's opaque identity is not a provenance certificate. |
| Numeric conversion | Content exposes `JSONNumber` and its exact integer and binary64 conversions; Liquid accepts machine `Int` and finite `Double`. | Define and test a deterministic, bounded exact-conversion policy with typed rejection when the value cannot be represented. Never silently round or use a JSON serialization roundtrip. |
| Policy identity | Liquid accepts a bounded opaque exact-byte identity with a closed HTML context. Content receipts expose revisions, while their underlying revision bytes are package-scoped. | Content and the bridge owner must specify a versioned, complete, unambiguous encoding and authorization policy; a revision's display string or one qualifier alone is not assumed to be complete authority. |
| Response | `LiquidVaporExactRenderer.renderRich` accepts the real admitted `LiquidSystemEnvironment` and returns a buffered Vapor `View`. | The host must compose independent budgets, retain producer owners through response completion, and choose a reviewed error, output-placement and middleware policy. A returned view alone does not prove transmission or disconnect behavior. |

The public producer and projection chain is not yet established in this check.
No stand-in generation, exposure, publication map or issuer has been created.
Content permits multiple differently named representations for one value,
while a Liquid decoration has one resident slot per supported context. The
bridge therefore needs an explicit host-selected name-to-slot mapping and must
reject ambiguous mappings instead of choosing an arbitrary representation.
Unavailable and optional-failure reasons must remain bounded and must not
expose raw error descriptions or private Content data in responses or logs.

The Content owner confirmed that no public issuance path for an accepted
generation, pinned read scope or prepared exposure exists yet. The owner's
dependency order is Schema/Compiler evidence and semantic ownership, typed
table and artifact cross-validation, admitted plan plus manifest/seal closure,
then Storage's atomic selection-and-pin and authenticated read scope; exposure
issuance must consume those real results. The owner identifies the separately
distributed Liquid adapter as responsible for enforcing declared exact
name-to-slot mappings and bounded numeric projection. Compiler owns admitted
plan and semantic policy identity; the adapter and host must also bind their
actual projection, renderer and host policies. The host and Vapor integration
must coordinate response completion and cancellation with retained exposure,
resource and generation-pin leases. The Content owner has not qualified the
diagnostic 33-pin graph or authorized an owner-lock change.

## Combined graph diagnostic

An otherwise unseeded temporary consumer referenced the Content archive and the
live Vapor worktree by local path. SwiftPM's default resolver exited 0 with 33
pins, using task-local mirrors for all dependencies. No product was built or
executed. Its generated lock SHA-256 is
`3a8523c7cf9ca2e74318f663568f22c1cc2d8be34c7de5cb890095332ba5172f`.

| Package | Qualified Vapor lock | Content lock | Isolated combined result |
| --- | --- | --- | --- |
| swift-nio-ssl | 2.37.5 `322f3c2` | revision `15e0b9e` | revision `15e0b9e` |
| swift-configuration | 1.2.2 `8bae88f` | not pinned | 1.3.0 `4e91607` |
| swift-collections | 1.6.0 `a0cb095` | 1.7.3 `35a1edc` | 1.6.0 `a0cb095` |

`swift-nio` 2.104.0 and `swift-crypto` 5.0.1 agree between the original locks.
Both owner lock hashes matched before and after the probe. The generated lock
is diagnostic only: adopting different pins requires a separate review and
fresh qualification by the owners. A successful resolve alone does not
establish source compatibility, runtime correctness or an end-to-end pass.

The diagnostic was subsequently extended without changing its 33 complete pin
entries. A public executable exercised `ContentExposureLimits.defaults` and a
real Vapor/Liquid root-and-partial render; it printed `COMBINED_GRAPH_SMOKE_OK`.
Copied unchanged tests then produced these separate results:

| Lane | Vapor test functions | Content public Core checks |
| --- | --- | --- |
| Debug | 69/69 | 14/14 |
| Release | 69/69 | 14/14 |
| Debug ASan | 69/69 | 14/14 |

These results predate the subsequent Vapor compatibility fix moving its new
profile error out of the existing public error enum. Re-run the affected lanes
against the changed source before treating them as current-source evidence.

The Vapor suite includes actual TCP concurrency and cancellation; ASan runtime
linkage was verified. Test-copy comparisons and Vapor source/lock checks passed
before and after. The Content checks are the portable public subset at the
archived commit, not its full suite or a newer Content source. The consumer
manifest was expanded to add test-only direct dependencies; SwiftPM retained
the earlier diagnostic lock's origin hash while resolving the same complete
pin entries. Thus these are seeded, locally mirrored diagnostic builds, not a
cold external lock-reproducibility claim. No accepted Content exposure is
involved, and the changed dependency states remain unadopted. Full Content,
full combined TSan, supported minimum runtime and external CI remain open.
Commands, input manifests, lock, mirror configuration, copied test source,
executables and raw outputs are retained in the local ignored
`Return/Rich-Local-2026-10-30/` directory.
