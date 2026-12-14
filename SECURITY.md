# Security policy

## Reporting a vulnerability

Use GitHub's private vulnerability reporting: [Security → Report a vulnerability](https://github.com/ThorFuchs/Swift-Liquid-Vapor/security/advisories/new). Do not put exploit details, credentials or real customer data in public issues. Include the package versions from your `Package.resolved`, your platform and `swift --version`, and a minimal generated reproducer.

Reports get best-effort review; there is no guaranteed response time.

If the problem is in Swift-Liquid's parser or renderer rather than in this adapter, report it to [Swift-Liquid](https://github.com/ThorFuchs/Swift-Liquid/security) instead.

## Supported versions

| Line | Vapor | Branch | Supported |
|---|---|---|---|
| 2.x | 5 | `main` | Latest release; while Vapor 5 is in beta, only the latest `2.0.0-beta.N` |
| 1.x | 4 | `vapor4` | Latest 1.x release |

## Scope

Templates are trusted application code. Liquid output is not HTML-escaped automatically: a template must use `| escape` for values that are not trusted HTML. Template names are not an authorization boundary; select templates only from trusted values (see ADR-004). The adapter never puts request data into a template context on its own and never reads files or the network. The template bundle, the context encoder and Swift-Liquid enforce finite limits; these are logical limits, not a CPU, memory or rate limit, and they do not prevent every denial-of-service attack. Your application owns authentication, logging, redaction and its error middleware.
