# Evidence Retention, Repository Size and Packaging

R1's `source/` snapshot is roughly 23.7 MB across hundreds of files. A handful of JSON files that record completed-output reclamation and cache cleanup consume most of it; the returned `SOURCE_DIFF.patch` is ~22 MB because many development/evidence files were added or modified. This is not a runtime library growth problem. It is a version-control / audit-evidence packaging choice.

**Retain immutable evidence:** original R1 ZIP, its 775 verified SHA-256 entries, Git bundle and original logs, all failed attempts and exact source/lock receipts. Never strip historical failures or rewrite existing Git objects in this wave.

Consider a clean future publication layout:
- **Versioned source:** `Sources`, `Tests`, `Package.swift`, setup/docs, minimum reproducibility scripts, fixed fixtures, machine-readable fixture hashes, concise qualification manifests and decisions.
- **Release/CI assets:** full raw command logs, process snapshots, multi-megabyte per-file deletion manifests, result transcripts, sanitizer raw logs, exact binary/build snapshots; each with immutable digests, linkage to source commit/toolchain and a verified download path.
- **No dependency cache or generated build products** in package archives or release source.

Such a reorganization requires an explicit history/integrity review and should be made in a new commit (never deleting the prior archival evidence or rewriting R1 commit). Do not relocate items without proving references and SHA-256 checks still resolve. If the user values complete evidence in the repository, preserving the heavier tracked source is valid—only describe the trade-off truthfully.

The R2 return packet should be compact and contain its review/briefing, manifest, diffs/commit and pointers to immutable R1 source; it need not embed the entire prior 22 MB patch again unless there are new source changes that require it.
