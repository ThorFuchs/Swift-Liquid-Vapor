# Public distribution review — 30 October 2026

Status: **PREPARED FOR REVIEW; NOT READY TO PUBLISH**. The owner has requested
eventual publication when the candidate meets its requirements. Content-issued
exposure end-to-end is a separate cross-repository gate; this record does not
claim it passed or automatically treat it as a prerequisite for every narrowly
scoped adapter publication.

## Actual remote and private history

`ThorFuchs/Swift-Liquid-Vapor` already exists on GitHub, is private, and has
`main` at `2bdfb66df1884d36050aedf62b06209983d43436`. The configured local
origin points to that repository. A read-only inspection found 315 tracked
files in that remote main snapshot containing local `/Users/` paths, including
291 files under `Evidence`; 412 Evidence files in total are tracked there.
The source tree also contains two tracked historical briefing ZIPs. A narrow
pattern scan found no matching GitHub token, OpenSSH/RSA/EC private-key header,
or OpenAI-style key in the current tracked files; this is not a secret audit or
a claim that other sensitive material is absent.

Making the existing repository public would expose its existing Git history,
not merely a clean new main. Preserve that private repository, its history and
the original receipts. Do not change its visibility, rewrite/delete its history
or publish the local evidence archives as a shortcut.

Two reviewable naming arrangements are possible:

1. Keep the current private repository at its name and publish a separate clean
   repository under a different, owner-selected name. This retains the current
   private URL and history, but the public package URL differs from the requested
   canonical name.
2. Preserve the current repository as private under an owner-approved archival
   name, then create a separate clean public repository at the desired name.
   This changes the private repository's URL/name and may affect existing clones,
   integrations and redirects. Do not perform the rename or creation until the
   exact operations and effects have been reviewed and specifically authorized.

In either case, the public repository would start from a reviewed source-only
snapshot and new public history, not a copy of private Git objects, historical
briefing ZIPs, local-path receipts or task-owned caches. The original history
and complete failure evidence remain private and unmodified.

## Review stage and boundaries

An ignored task-owned `Public-Distribution-Review-v4` directory is a **draft**,
not a publication artifact. It contains the current package manifest and lock,
original adapter source, tests and fixtures, the minimal example, Apache
license, existing notices, historical and active upstream records, and a draft
standalone README. It excludes all Git
history, historical `Evidence`, briefing ZIPs, local return logs and build
outputs, scripts that encode historical private paths, and the self-hosted CI
workflow. Its inventory, hashes and a limited local-path/credential-pattern scan
are retained beside the draft. The draft's selected Liquid revision is currently
unavailable from the public upstream; no clean external resolve is claimed.
The review archive SHA-256 is
`03455b31a615139a114b6c289c9647930787398c796e1450374b619380f4fbde`.
Its manifest verification passed, and the staged adapter source and tests
matched the current worktree byte for byte. The 33-file inventory reported no
symlinks or matches for the documented limited scan patterns.

The existing NOTICE still explicitly leaves attribution and initial publication
terms for maintainer review. Apache-2.0 original-source terms, the Liquid NOTICE,
Vapor MIT attribution and applicable transitive distribution obligations must be
reviewed for the actual source-only distribution. This record does not change
the license or certify legal compliance. The draft excludes the old CI workflow;
any public CI must have a separately reviewed trust model and real run evidence.

## Open gates and current evidence

- The selected Liquid `902ecadadf9bca20adc5b496ddec47f058e016a3` was not found
  by the public GitHub commit API on this date. Its owner is recovering and
  requalifying that exact source. Until an accepted immutable upstream revision
  is actually reachable, a public package using this pin cannot be installed.
- Before the subsequent public-error-enum compatibility fix, the local source
  and 31-pin lock passed 69 Vapor test functions each in Debug, Release and
  ASan. Fresh post-fix source-matched Debug, Release and ASan runs also passed
  69/69 each; a separate public-API consumer, including an exhaustive legacy
  error switch, built and ran using locally cached pins and a local Liquid mirror.
  The consumer's explicit local package name was also checked from a differently
  named checkout, with the original 31 pins enforced; an initial temporary
  resolution drift is retained separately.
  The deprecated-native-engine Release abort remains recorded. An independent
  online cold consumer has not been established.
- The pre-fix rich candidate added a case to the existing `LiquidVaporError`,
  breaking a previously exhaustive public-client switch. The working candidate
  restores the old enum and puts the profile error in `LiquidVaporExactError`.
  Separate-module baseline and fixed controls compile; the pre-fix control fails
  as expected. The public consumer now includes the exhaustive-switch fixture.
- Full TSan fails during Collections compilation before tests, the minimum
  macOS 26.2 runtime has not been exercised, and trusted external CI is not
  qualified. Do not claim these lanes passed or silently grant a waiver.
- The private GitHub repository currently reports zero self-hosted runners and
  unprotected `main`. The historical [workflow run](https://github.com/ThorFuchs/Swift-Liquid-Vapor/actions/runs/39124293053)
  failed with zero jobs; its cause was not established. The local workflow
  predicate model passed 90 cases, which is not a remote CI run.
- The original bootstrap verifier failed against this branch because it read the
  historical 1.3.1 upstream record and the root manifest was stale. The audit
  now checks the separate active candidate record against `Package.swift`, the
  full lock digest, origin hash, count and direct dependency identities. Its
  refreshed manifest check passed; a disposable altered-Liquid-lock control
  failed as intended. The historical upstream record was not rewritten.
- Stable claims about full Shopify conformance, performance, public Content
  issuance, response completion, shared resource accounting and automatic HTML
  safety remain outside the executed evidence.

No public repository creation, push, visibility change, merge, tag or release
was performed during this review.
