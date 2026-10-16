# Runtime-name release policy proposal — 2026-10-16

**Maintainer choice remains deferred. Recommend candidate A for a reviewed beta;
scalar-exact runtime template identity is unsupported.** The shipping API and
upstream commits remain unchanged. No strictness flag or normalization is added.

Declaration admission rejects exact duplicates, canonical-equivalent aliases and
exact/suffix collisions. Runtime root lookup and native include/render resolve
through Swift String dictionaries. These are separate properties. Model keys in
LiquidObject retain their own scalar-exact behavior and do not fix template names.

`R1NamingTests` probes composed U+00E9 against U+0065 U+0301, and ASCII U+004B
against U+212A KELVIN SIGN. It checks root lookup, literal include, dynamic include,
isolated literal render, both direct and `.liquid` fallback declarations, case
distinction, native exact-before-suffix precedence, traversal, absolute names,
backslash, NUL and literal percent sequences. Runtime rows record input/output
UTF-8 bytes as base64; the executed results are in UNICODE_PARTIAL_PROBES.json.

Candidate A documents canonical aliases and requires trusted templates and fixed,
trusted selection values wherever selection affects authorization. A caller
allowlist must compare UTF-8/scalars exactly at every root and dynamic lookup
boundary. ASCII declarations alone do not prevent Kelvin-sign aliasing. The
adapter cannot prove interception of all nested dictionary lookups, so it does
not ship a cosmetic ASCII-only admission helper or advertise a strict profile.
The configured template count/name/source limits apply to declarations. Arbitrary
requested root strings are validated for shape, but the declaration name-byte
setting is not a stored runtime lookup-length quota. Hosts must bound candidate
input and validate trusted selection values before requesting a root or dynamic
partial; this API is not an authorization or hostile-name sandbox.

Candidate B requires a separately authorized upstream ordered scalar-exact partial
registry covering root/include/render. Keep the dictionary overload compatible;
define true duplicates, suffix fallback, errors, finite retained key storage and
cancellation. Requalify the engine and adapter together. The O0.5 UPSTREAM_RFC.md
and ADR-004 retain this proposal; no upstream edit or remote issue was made.

The prerelease decision is A with explicit limitations or B with upstream work.
No public release contract is selected on the maintainer's behalf.
