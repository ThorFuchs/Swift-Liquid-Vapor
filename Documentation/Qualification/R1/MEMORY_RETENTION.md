# Controlled buffered-retention diagnostic — 2026-10-16

The isolated Debug test process ran only
R1ResourceTests.controlledBufferedWorkload (1/1, exit 0). It constructs a 786,432-byte
UTF-8 model string (131,072 repetitions of é plus emoji), a five-byte model key,
an 11-byte parsed source, a completed LiquidObject, native output String and View
Data. The source registry plus selected-root admission charge is 22 bytes. All
named representations are explicitly kept alive at the measurement boundary.
The fixture first renders directly through LiquidEngine, then through the adapter
while retaining the first object/output. This deliberately retention-heavy
composition makes overlapping representations observable without a shipping test
hook; it is not an allocation trace or exact peak for one ordinary render call.

Darwin getrusage(RUSAGE_SELF).ru_maxrss reported a process lifetime high-water RSS
of 39,845,888 bytes before and 43,417,600 bytes after. The difference is 3,571,712
bytes. This measures the isolated test process, including loaded frameworks,
allocator effects and test harness. It is not a measurement of exact live retained
bytes or a general worst-case allocation bound. Sampling cannot assign every
resident page to one representation, and Swift value storage can be shared.

The full-suite process's resource row is deliberately not used as the isolated
result because other tests can run concurrently. Raw dedicated-test output and
source/lock receipts accompany the return. This is correctness/resource research;
there is no throughput or comparative performance claim.

The UTF-8 boundary fixture tests one-below, exact and one-above source, model
key-plus-value and output quotas, with é, emoji and combining marks. The nine-byte
output is admitted at nine and ten bytes and rejected at eight. No incomplete View
is accepted. Original node/depth, large-context, operational and cancellation
regressions remain in the full suite.

Encoder boxes and the finished LiquidObject can temporarily overlap; native
runtime conversion has its own allocations; source strings/AST remain retained;
the final output String and Data can coexist. The renderer is buffered. Separate
finite logical quotas do not compose into a single RSS/work ceiling, and trusted
Encodable/filter code can allocate or perform arbitrary work outside those meters.
No streaming, backpressure or cross-library cumulative ledger is implemented.
