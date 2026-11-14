# Rich public consumer

This development-only executable exercises the public `LiquidVapor` and
`Liquid` APIs with a generic resident environment and exact partials. It checks
the adopted render scope, descriptor access and once-encoded text. It does not
construct a Content exposure, certify HTML placement or constitute end-to-end
Content qualification.

It also compiles an exhaustive switch written against the original public
`LiquidVaporError` cases, guarding source compatibility for existing clients.
The local dependency has an explicit package name, so the fixture does not
depend on the name of the parent checkout directory.

The integration selects the published Swift-Liquid 2.0.0 release. See
`Documentation/Qualification/Liquid2-2026-11-14/STATUS.md` for the current
consumer qualification and remaining adapter release holds.

On 14 November the standalone consumer resolved, built and ran against the
31-pin adapter graph with a seeded, forced lock and no Liquid URL mirror. It
printed `RICH_PUBLIC_CONSUMER_OK`; this is not a cold independent resolution.

On 30 October 2026 a separate copy built and ran with its own SwiftPM scratch
and cache, the seeded 31-pin lock, and task-local mirrors for the dependency
repositories. It printed `RICH_PUBLIC_CONSUMER_OK`. The run did not establish
that the unpublished candidate can be resolved from an external network.
