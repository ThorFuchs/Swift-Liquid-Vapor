# Lock qualification — 2026-10-16

**Resolver-generated and native-build/test qualified on the recorded environment.**
The original manually assembled candidate was preserved byte for byte and removed
before the successful normal resolution of the actual adapter manifest. No new
lock was manufactured. The genuine generated root lock adds an originHash and
changes three URL spellings; all 31 version/revision states equal the candidate.
This equality is an observation after normal resolution, not retrospective proof
that the candidate was independently valid.

Candidate SHA-256: `0eeb6f8a00861482bb56bd7081823ca1ae3c94c37cf04a28da7ef8e51bdbaf28`.
Generated root SHA-256: `96607a33c9927fbc73932604c86343a667dd5c5aabb6783778f93566cc39394e`.
Origin hash: `528d76f08a1da88fd57371a9872e441684d36ffff89ce3bbd6f551d22f0e308f`.

Normal root resolution exited 0; all 31 actual materialized checkout heads match
this lock and tracked upstream sources are clean. Full native Debug/Release
builds and complete 57-test suites exited 0 with automatic resolution disabled.
The separate public consumer resolved normally and built with the same 31 states;
its genuine lock is saved separately. The direct revisions remain frozen, not
moving main branches. Both tag-to-SHA identities were checked. Earlier candidate,
Liquid-only and successful Vapor-only locks remain separately labeled.

| Identity | Version / revision requirement | Resolved commit |
|---|---|---|
| async-http-client | 1.35.0 | `4603a8036d921ea999fadb742931546c341f4bd7` |
| console-kit | 5.0.0-beta.2 | `27a3a13fcbc16295f7010d1c119a1c7990291aa7` |
| multipart-kit | 5.0.0-beta.2 | `a97308911fec948fd47a3d464465114b648e96b2` |
| routing-kit | 5.0.0-beta.3 | `96f0fa9b25a870ec5920ee2eaf69e41a6a610a20` |
| swift-algorithms | 1.2.1 | `87e50f483c54e6efd60e885f7f5aa946cee68023` |
| swift-asn1 | 1.7.3 | `3b6410f7dee09eb33cdd26260c5fd47fda19b0e2` |
| swift-async-algorithms | 1.1.5 | `3da39bbc4e687d4192af7c9cf4eab805745a0b9c` |
| swift-atomics | 1.3.1 | `0442cb5a3f98ab802acb777929fdb446bda11a34` |
| swift-certificates | 1.21.0 | `ff86b924ead66f853b8baf91f3c41926a8f36177` |
| swift-collections | 1.6.0 | `a0cb0954ecb21e4e31b0070e6ed5674e8556685a` |
| swift-configuration | 1.2.2 | `8bae88f79dbddec793390c5bf3e2abb4ac2ece42` |
| swift-crypto | 5.0.1 | `1c80d3aff53fedc445b60692980cb4f19a618657` |
| swift-distributed-tracing | 1.5.0 | `cc504a45f6ce73ce6067837d7ac19fa67b229a56` |
| swift-http-api-proposal | 0.2.1 | `87932ba04479c080ff63e0cd7834e093afcf017a` |
| swift-http-server | 0.3.0 | `cc494f5ceebd06727c6e250bb502c405f912836b` |
| swift-http-structured-headers | 1.7.0 | `933538faa42c432d385f02e07df0ace7c5ecfc47` |
| swift-http-types | 1.8.0 | `bff4b6903cdc99dda49649dd52f46c11cfd3ed50` |
| swift-liquid | frozen revision | `fb81cf4ff01f1bf098ceb5fff65638b1271294e0` |
| swift-log | 1.16.1 | `4038b6a4f74a1426f47eb1dd5b4bb5628a15d597` |
| swift-metrics | 2.12.0 | `9467f9cc3c32b4386fad1ecc4618328887ef5758` |
| swift-nio | 2.104.0 | `6db9d9abd92ad7399b8a564cafbb87d3507245fa` |
| swift-nio-extras | 1.35.1 | `41449336c8ecfadac6b4b5be75f9c3c306e61ced` |
| swift-nio-http2 | 1.46.0 | `0f3e54e29c944c2e835ad52159da7d9e1c94ac69` |
| swift-nio-ssl | 2.37.5 | `322f3c2a4a21df31c84ca416bf65ee5e9059e440` |
| swift-nio-transport-services | 1.28.0 | `67787bb645a5e67d2edcdfbe48a216cc549222d5` |
| swift-numerics | 1.1.1 | `0c0290ff6b24942dadb83a929ffaaa1481df04a2` |
| swift-service-context | 1.3.0 | `d0997351b0c7779017f88e7a93bc30a1878d7f29` |
| swift-service-lifecycle | 2.13.0 | `a18ee16b8039866fd919bdb4e8e906882d4ecc75` |
| swift-syntax | 602.0.0 | `4799286537280063c85a32f09884cfbca301b1a1` |
| swift-system | 1.8.1 | `869129b7bf4ecc57b97d0193ad29690ca2134750` |
| vapor | frozen revision | `88754c79b3bb298e2ff2765b092691aae8c757b1` |

The qualification is tied to the explicit package-manager/compiler/SDK/library
selection in TOOLCHAIN_SELECTION.md. It does not assert that unseeded resolution
works with Xcode's bundled package manager or every Swift 6.4 installation.
