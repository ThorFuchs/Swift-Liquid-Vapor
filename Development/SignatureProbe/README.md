# Standalone source-signature probe (non-production)

This directory contains local, **deliberately incomplete** stand-ins for the `Liquid` and `Vapor` *public signature shapes* used by the adapter. It was created because the research container has only Swift 6.2.1 and cannot resolve Vapor 5 with native Swift 6.4. The stand-ins are not vendor code and must **never** be copied into the production SwiftPM package or treated as equivalent implementations.

Run `Scripts/run_signature_probe.sh`. The script builds a disposable Swift 6.2 package containing the real adapter sources, stand-ins, and `ContextEncodingTests`/`TemplatesTests` (16 local tests). It also builds all target sources, but does not run actual Liquid rendering or Vapor route integration. Native tests with the exact upstream libraries remain mandatory before release.

The probe is useful for catching Swift compiler type errors and validating our *own* bounded Encoder tree and source-map admission behavior. It is not a Shopify conformance, Vapor API compatibility or performance test.
