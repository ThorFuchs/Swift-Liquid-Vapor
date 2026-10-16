# Host-owned policy example (proposed, not an adapter default)

This independent SwiftPM package is executable through its native tests; it does
not add a server executable or product to the shipping package. Source uses only
public modules/API: LiquidVapor, Vapor, Foundation, and the frozen graph's Logging
and HTTPTypes. No private/testable import, new engine or dependency revision.

`withPolicyExample` binds a no-op ambient logger for the whole scoped lifecycle,
installs the explicit middleware, registers a greeting and shuts the app down.
The host provides a typed `PublicErrorEvent` exporter. The standalone TCP tests
use VaporTesting (test target only). This replaces arbitrary framework logs with
three closed fields; production observability/auth/CORS requirements need host
review. See [the policy and limitations](../../Documentation/Qualification/R2/HTTP_POLICY_AND_TESTS.md).

Reproduce with the reviewed R1 SwiftPM/Xcode selection and private writable paths:

```sh
python3 Scripts/run_r2.py --label my-host-debug --scope host test --disable-automatic-resolution -c debug --jobs 4 -Xswiftc -strict-concurrency=complete -Xswiftc -warnings-as-errors
python3 Scripts/run_r2.py --label my-host-release --scope host test --disable-automatic-resolution -c release --jobs 4 -Xswiftc -strict-concurrency=complete -Xswiftc -warnings-as-errors
```

Run from the repository root. The helper deliberately reuses the declared warm
R1 profile and waits for a host launch gap; it does not simulate external CI.
A fresh operator can use `ci_r1.py --package-path Development/R2-HostPolicy` with
new independent profile paths, normal resolution and `--consumer-lock` to compare
all 31 revision/version states against root lock before building. Consumer lock
originHash differs legitimately; never hand-assemble the lock or re-pin.

`exactAllowedRoot` is only finite exact-UTF8 allowlist guidance. Bound candidate
input before calling it. It cannot guard nested Liquid include/render; it is not
a strict-name engine feature. General scalar-exact identity remains unsupported.

No host production adoption or release policy is approved by these examples.
