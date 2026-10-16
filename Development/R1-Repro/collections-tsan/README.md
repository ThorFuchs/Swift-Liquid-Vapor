# One-pin ThreadSanitizer compiler control

Original marker source; no external implementation is copied. The one upstream
revision equals the accepted root lock's Swift Collections 1.6.0 commit. The
UnstableContainersPreview trait matches the full package's observed compile flags.
This diagnostic manifest does not change the shipping manifest or its lock.

Run Scripts/run_r1_collections_repro.py with the reviewed R1 toolchain variables.
It resolves normally with no candidate lock, builds Debug, then attempts TSan in
independent private paths. It refuses to overwrite its original evidence/profile.
The returned generated lock has one genuine pin. Ordinary Debug passes; TSan
reproduces the lifetime-dependent deinit rejection without Liquid/Vapor.
