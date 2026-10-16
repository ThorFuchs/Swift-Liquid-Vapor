# R2 legal, distribution and release decision sheet

**Public release HOLD; owner approval PENDING.** Existing LICENSE and NOTICE are
unchanged. Copyright ownership, contribution terms and initial publication rights
have not been inferred from Git author names or source comments. No repository
visibility, license, tag or release action occurred.

R2 re-audits all 31 actual checkout HEADs against the accepted generated lock,
checks tracked cleanliness and records root license/notice bytes and hashes.
The inventory is provenance, not an approval of every distribution scenario.
The full locked ledger and license texts are provided in the return. Swift-Liquid
is Apache-2.0; Vapor and its routing/multipart/console components have MIT terms;
the remaining graph includes Apache licenses with project-specific exceptions
and bundled notices. Review the actual per-file terms; do not replace the ledger
with a blanket statement that all dependencies have one identical license.

| Distribution item | Prepared evidence/action | Approval state |
|---|---|---|
| Original adapter source | Existing Apache LICENSE, proposed contributor NOTICE, unchanged source/API hashes | Copyright holder and initial terms PENDING |
| New host example/tooling/docs | Original work within this repository, SPDX where applicable, no copied engine | Contribution/publication review PENDING |
| Swift-Liquid | Exact revision, original LICENSE/NOTICE hashes/text | Retention/distribution review PENDING |
| Vapor and MIT components | Exact revisions, original license copyright/permission text | Include applicable text in intended distribution; owner review PENDING |
| Apache/exception-bearing transitive packages | 31-pin ledger, root and nested notice/license inventory | Review exception and bundled-code obligations for source vs linked binary |
| Third-party source copying | No engine/framework implementation vendored in adapter | New copies require per-file provenance and review |
| Binary/package publication | No binary is being published; package depends on Vapor beta | Separate signed approval required |

Review checkpoints derived from the original texts: retain applicable licenses,
copyright/attribution notices and Apache NOTICE material; identify modified
third-party files if any; preserve MIT permission/copyright text in applicable
copies; inspect bundled crypto/SSL/system-code terms independently. Source-only
adapter distribution and linked application binaries have different contents.
The maintainer must approve the concrete distribution and notice set; no license
compatibility certification or new legal terms are asserted here.

Primary text references: [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0)
and [MIT](https://opensource.org/license/mit). Actual frozen upstream license and
notice files, including exceptions, govern the recorded components.

Decision sheet:

| Decision | Recommendation | Owner status |
|---|---|---|
| Naming | B for eventual stable; A only an explicitly restricted beta | PENDING |
| HTTP policy | Approve/adapt explicitly host-owned, structurally closed example | PENDING |
| External CI | Provision trusted protected-main runner/remote through separate approval | BLOCKED: absent remote |
| Full TSan | Approve sanitized report or separately qualify supported compiler/graph change | BLOCKED; no waiver granted |
| macOS minimum | Obtain genuine 26.2 runtime witness; current runtime qualification only 27.0 | NOT_EXECUTED; exception PENDING |
| Copyright/NOTICE/contributions | Confirm owner, proposed Apache terms and notice set | PENDING |
| Public release | HOLD until decisions and required external evidence | NOT AUTHORIZED |

This is a private engineering return for inspection. No public beta or stable
readiness is asserted. No merge, push, PR, tag, registry submission or release.
