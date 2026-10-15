# Third-party software notices

No external source files have been copied into this bootstrap's `Sources` tree.

- **Swift-Liquid 1.3.1**, by Thorsten Fuchs, Apache-2.0, https://github.com/ThorFuchs/Swift-Liquid — direct SwiftPM library dependency.
- **Vapor 5.0.0-beta.4**, Vapor Project contributors, MIT, https://github.com/vapor/vapor — direct SwiftPM library dependency. `VaporTesting` is a test-only product. This has a separate transitive dependency tree (SwiftNIO, logging, crypto, etc.) managed through SwiftPM. The package has NOT copied those source files.
- **Leaf/LeafKit**, Vapor Project, MIT, is a source of architectural reference only (Vapor4 package APIs are intentionally not used).

If the project later copies or adapts third-party code, add per-file source provenance and retain upstream license and attribution requirements. Do not claim that architecture ideas are verbatim licensed source without a code-copy audit.
