# R1 — Maintainer-facing prerelease decision checklist

**Engineering acceptance is not a publishing command.** The user must separately authorize a merge, release tag, GitHub upload and initial license/attribution after reviewing this dossier.

| Item | Required status before first public prerelease |
|---|---|
| Frozen production repo commit and public API | Exact reviewed source, one `LiquidVapor` product, no accidental ABI/symbol changes |
| Direct upstream pins | Swift-Liquid `fb81cf4`, Vapor `88754c7` or explicit upgrade requalification |
| Entire resolved graph | Genuine normal 31-pin lock with audited current checkouts and no handcrafted replacement |
| CI runner | Actual cold-checkout resolving, Debug/Release builds & tests, valid Xcode+SwiftPM selection and immutable logs |
| Integration tests | Real 57/57 or more, no regressions, concurrency and HTTP response bytes |
| Partial identity | Maintainer explicitly chooses documented prerelease limitation or verified restricted/strict runtime behavior; no false exactness claim |
| Error & security | Secret/body/header redaction proof in release-like environment; explicit Liquid escaping remains unchanged |
| Sanitizers | Full-package ASan/TSan executed and passing where supported; otherwise explicit limitation and maintainer exception only |
| Platform | macOS 26.2 runtime demonstrated or support stated as only a declared minimum with real tested version |
| Resource boundaries | Separate finite-budget documentation; honest retained-memory study and resource failures |
| Documentation/examples | README with Vapor 5 `.provided`, warning against legacy `app.views.use`, compiled independent sample |
| License/NOTICE | User-approved copyright attribution, Apache-2.0 compatibility, MIT Vapor notices; avoid pretending SHA hashes are legal advice |
| Source reproducibility | `git diff --check` clean, manifest/lock checks, tests, original failed receipts, source archive rebuilt and hashed |
| Versioning | Adapter first prerelease version is a maintainer choice; Vapor beta pin explicitly disclosed |
| Publication | **NOT AUTOMATIC**; separate authorization to merge, tag, push, create GitHub release or update registry |

## Candidate result states

- **RC-engineering pass / no publication:** qualification complete but user has not authorized tagging.
- **RC partial:** CI/sanitizer/OS floor pending, with known excluded claims and named decisions.
- **Blocked:** unresolved identity/security issue whose chosen release contract cannot be truthfully satisfied.
- **Not attempted:** a lane not executed; never count as a passing check.
