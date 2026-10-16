# Ready-to-paste Codex R2 kickoff

Review the attached `Swift-Liquid-Vapor-R2-ControlTower-2026-10-16.zip` against the live `Swift-Liquid-Vapor` checkout. Read `CODEX_R2_KICKOFF.md` and all linked architecture, trust, security, naming and qualification contracts before implementation.

Start from R1 commit `f4e6578204ea327df48263dac6c1f309cbbe7f75`, preserve the original branch, freeze Swift-Liquid `fb81cf4ff01f1bf098ceb5fff65638b1271294e0`, Vapor `88754c79b3bb298e2ff2765b092691aae8c757b1`, and 31-pin lock SHA `96607a33c9927fbc73932604c86343a667dd5c5aabb6783778f93566cc39394e`. Use a clean R2 branch and record all changes.

Execute R2-G0..R2-G6 in the prescribed order. In particular, **harden the persistent self-hosted `pull_request` workflow before any external CI activation**. Qualify an intentionally host-owned error/logging policy with real TCP response/header/log tests, and prepare the Unicode policy A/B decision. Keep full-package TSan clearly BLOCKED under the frozen Swift Collections 1.6.0/toolchain diagnostic; provide an upstream-ready issue draft, but do not file it or change pins without separate approval. No 26.2 runtime claim without a real run. If the remote/runner is not available, return a documented BLOCKED state rather than attempting unrelated infrastructure work.

Do not implement new engine features, silently edit Swift-Liquid or Vapor, create/push/tag a repo, publish, or approve a release. Return a complete dated R2 ZIP with source/lock hashes, all real receipts, tests, failed attempts, explicit gate statuses, maintainer decisions still pending, and the narrow next recommended move.
