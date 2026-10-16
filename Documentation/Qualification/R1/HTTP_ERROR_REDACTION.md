# HTTP error disclosure and proposed host policy — 2026-10-16

R1HTTPErrorTests uses actual VaporTesting localhost TCP requests under development,
testing and production environments, plus a proposed production-policy fixture.
Each route verifies populated Authorization, Cookie, User-Agent, authenticated
Principal and session state; only an explicit model enters rendering. All values
are synthetic sentinels. Logs are captured in a private synchronized test store;
only disclosure booleans are exported. Error response samples replace sentinels
with [REDACTED]. No real credentials are used.

The 15 failure categories are missing root, unknown strict filter, missing partial,
throwing host filter, self-cancellation at an attempted async-filter await, throwing model,
integer overflow, nonfinite input, Date/Data/Decimal rejection, wrong-kind root,
native source/output quotas, and a deliberately sensitive host Abort. Assertions
cover 500, JSON media type, decoded error envelope, absence of partial prefix/suffix,
known-secret presence/absence in bodies and headers, and captured logs. All 57
original regressions remain in the full suite, including 17-operation concurrent
isolation, exact raw/escape Unicode bytes, early cancellation and cancellation
after actual output before the shared production View finalizer.

The root await_cancel fixture cancels before Task.sleep; it does not by itself
prove cancellation after suspension. A separate independent-consumer TCP test
stores a checked continuation inside an actor, waits for actor re-entry to observe
the parked filter, cancels the child render, then releases that continuation.
The resumed filter checks cancellation and publishes no View; HTTP is 500/JSON
without prefix, suffix or model sentinel. This controlled suspension witness is
qualified in its own native Debug consumer lane, separately from the 62-test root
Debug/Release/ASan receipts. It is not a client-disconnect claim.

Pinned Vapor's default middleware uses Environment.isRelease, which is based on
the compiler configuration, not the environment's name. A Debug .production app
can therefore disclose ordinary host error descriptions. Release masks ordinary
errors as "Something went wrong." in all three environments. AbortError reasons
and headers are preserved even in Release; DebuggableError has a separate exposed
reason branch. The default logger receives error and User-Agent metadata at the
error's level (ordinary errors at debug). Public log sinks need their own policy.

The test-only proposal replaces default error and route-logging middleware with a
fixed JSON 500 envelope and no raw-error logging, then adds session middleware. It
deliberately maps all failures to a fixed response, including Abort; a real app
must review authentication, validation/status handling, operational observability
and other middleware before adopting it. Merely adding an outer catcher around
the default error middleware cannot redact errors already handled inside it.

This is a maintainer-review recommendation, not a shipping adapter behavior change
or a general Vapor security certification. The adapter propagates typed admission
errors, native operational failures, host errors and cancellation. Host callbacks
may put secrets into error descriptions or Abort headers. **A public deployment
without a reviewed error/logging policy remains a release blocker.** No Vapor
upstream edit or silent framework status mapping is performed.

Raw Liquid output remains raw HTML, and |escape performs Liquid's explicit
escaping. It does not secure JavaScript, CSS, URLs or arbitrary attribute contexts.
Trusted-template policy, context-specific encoding and CSP belong to the host.
The tests do not qualify client-disconnect cancellation, streaming or backpressure.
Executed case records, media types and sanitized bodies accompany this document.
