# R1 independent public consumer

The library source is a byte-for-byte copy of Examples/MinimalVapor5.swift.example
and imports only LiquidVapor and Vapor. The manifest's adapter path is relative to
this directory and is relocatable with the source tree. Vapor's revision stays
frozen. VaporTesting is declared only for the test target.

The lifecycle test constructs the public example app, serves its actual route
over scoped localhost TCP through VaporTesting, checks exact status/media/body and
shuts the app down on success or failure. It does not start a standalone server
product. The consumer has a separate normal resolver-generated lock and compares
all dependency states with the adapter's 31-pin graph; its originHash can differ.

Use Scripts/ci_r1.py with this directory as --package-path, an independent profile,
and --consumer-lock for normal resolution, then test with automatic resolution
disabled. Cache provenance and executed commands belong in the R1 evidence.

A second TCP test parks a host filter on a checked continuation, cancels the child
render only after actor re-entry confirms suspension, then resumes the filter.
It verifies terminal cancellation with a JSON 500 and no model or partial output.
This supplementary native Debug lane is distinct from the root's 62-test matrix.
