# R2 evidence and package hygiene

R1 original ZIP remains immutable at SHA-256
`8d8fc66ce2ecb36e5d535ed25958ce80d6be702258514be5a05beb3dbaee9c64`;
all 775 entries and CRC were reverified. R2 does not rewrite history or delete
prior failures. Its return includes that exact archive for prior raw logs rather
than embedding the old 22 MB patch a second time as a top-level artifact.

For new R2 receipts only, Git retains FINAL_NATIVE_VERIFICATION.json plus a
complete RECEIPTS.sha256 and INDEX.json. Raw transcripts, large compressed cleanup
inventories and license-text archives remain intact in final `logs/R2/`, covered
by the top-level packet manifest. This changes no previously committed R1
evidence or history. The local final ZIP is the verified review asset; permanent
remote asset hosting has not been authorized/provisioned. The source index gives
the exact return filename and per-file digests needed to resolve its references.

Versioned implementation, fixtures, concise manifests and decisions are distinct
from generated native output. New raw R2 logs are retained in the return with
source/toolchain/lock receipts. Dependency caches, fetched checkouts, compiled
modules and build products are excluded. Original historical source evidence is
preserved as tracked; no relocation or history surgery is performed in R2.

Future publication layout proposal: keep minimal reproducible source/tests/docs
and concise evidence indexes in Git; attach full raw transcripts and output hash
inventories as immutable assets with verified stable URLs and SHA-256 linkage.
No such hosting or reorganization is authorized or performed now. Full historical
evidence in Git is heavier but reviewable. A future move needs integrity/reference
proof and separate history review.

HTTP fixtures contain synthetic secrets only; safe responses/events are exported.
Sanitized issue draft replaces personal paths with named placeholders and is not
posted. Machine-local native command paths remain local evidence, not a public
support promise. The final packet records any redaction, original hash and scope;
do not silently edit raw failure receipts or imply sanitized bytes are originals.

Each native command records exact argv/environment selection, before/after source
hashes, lock hash, exit, timeout/resource stop, duration and process evidence. R2
waits for host SwiftPM launch gaps and serializes its own commands. Other jobs
can start later; receipts do not claim exclusive control of the Mac. Cleanup, if
needed, is confined to completed task-owned outputs after recording their hashes.
