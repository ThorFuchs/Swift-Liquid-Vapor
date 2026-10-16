# O0.5 resolver fixtures — 2026-10-16

These are original graph-only fixtures. Marker targets do not implement or replace
Liquid or Vapor and cannot qualify a native protocol, HTTP route or rendering
semantics. No third-party implementation is vendored here.

`trait-repro` records the three executed local named/default-trait controls.
`trait-edges` was prepared but not executed. `collections-repro` records the
executed real Collections 1.6.0 / Async Algorithms 1.1.5 controls, including
conditional traits and `.git` URL spelling. All completed Xcode controls resolved
successfully; they did not reproduce the full Vapor graph's noncompletion.
The `release-compatible` copy is a fresh no-lock control for the installed SwiftPM
release with Xcode's real manifest libraries, compiler and SDK.

The smallest root that actually reproduced the full graph's bounded noncompletion
is the single frozen Vapor dependency in the supplied three-way matrix. Its exact
manifest, log and process sample are under
`Evidence/O0_5-2026-10-16/graph-matrix/vapor-only/`. A successful comparison uses
the same root and the documented tool selection; see the compatible resolve
receipts. This is not a globally minimized internal SwiftPM defect certificate.

The snapshots preserve the exact manifests and genuine generated locks used on
this host. Local Git fixture URLs contain absolute original paths. On a fresh
source checkout, regenerate those URLs and local Git tags with:

```sh
python3 Scripts/prepare_trait_repro_o0_5.py
python3 Scripts/prepare_trait_edges_o0_5.py
python3 Scripts/prepare_collections_repro_o0_5.py
```

The generators refuse to overwrite an existing `.build/O0_5-2026-10-16` fixture
family. Their outputs are disposable local packages, not upstream checkouts.
Resolve one at a time with `Scripts/run_o0_5.py` and a new label/profile, preserving
the exact selected compiler/SDK/library settings from the qualification receipts.
The three-way generator is imported unchanged from the supplied briefing by
`Scripts/graph_matrix_o0_5.py`; use `--dry-run` to inspect it before execution.
