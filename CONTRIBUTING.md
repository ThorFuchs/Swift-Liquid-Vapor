# Contributing

Thank you for helping. Bug reports, documentation fixes and focused improvements to the renderer, the template bundles or the context encoder are welcome. Changes to the Liquid language itself belong in [Swift-Liquid](https://github.com/ThorFuchs/Swift-Liquid).

## Report a problem

Open a [GitHub issue](https://github.com/ThorFuchs/Swift-Liquid-Vapor/issues/new/choose) with:
- the package versions from `Package.resolved` (Swift-Liquid, Vapor);
- your OS, architecture and `swift --version`;
- a minimal template and model that reproduce the problem, and what you expected.

Never include credentials or real customer data. Report security issues privately; see [SECURITY.md](SECURITY.md).

## Make a change

1. Branch from `main` and open a pull request.
2. Add or update a Swift Testing test for any behavior change.
3. Run `swift build` and `swift test`. CI runs the tests on Linux and builds the package and its tests on macOS.
4. Update `CHANGELOG.md` under "Unreleased".

## Releases

The major version tracks the Vapor major: `main` is Vapor 5 and releases `2.x` (`2.0.0-beta.N` while Vapor 5 is in beta), `vapor4` is Vapor 4 and releases `1.x`. Fixes that apply to both lines land on `main` first and are ported to `vapor4`. The maintainer tags releases from the line's branch, as plain SemVer tags without a `v` prefix. Before a tag: CI is green on the branch, the "Unreleased" changelog section gets the version and date, and the README's status line is updated.

Changes to public API, dependencies or supported platforms need a short ADR in `Documentation/Decisions/`.
