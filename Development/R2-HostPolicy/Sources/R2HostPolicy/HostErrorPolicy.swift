// SPDX-License-Identifier: Apache-2.0
import Foundation
import HTTPTypes
import LiquidVapor
import Logging
import Vapor

/// Closed host diagnostic vocabulary. No Error, Request, principal or metadata bag.
public struct PublicErrorEvent: Encodable, Sendable {
    public enum Category: String, Encodable, Sendable {
        case expectedHTTP = "expected_http"
        case cancelled, admission, unexpected, returnedFailure = "returned_failure"
        case authenticationDenied = "authentication_denied", auditDenied = "audit_denied"
    }
    public let category: Category
    public let status: Int
    public let requestID: UUID
}

/// Trusted host decisions, NEVER parsed/copied from error or response headers.
/// This finite example vocabulary deliberately cannot express arbitrary realms/origins/URLs.
public struct ApprovedFailureMetadata: Sendable {
    public enum Challenge: Sendable { case basic, bearer }
    public enum Method: String, Sendable { case GET, HEAD, POST, OPTIONS }
    public struct RateLimit: Sendable {
        public let limit: UInt16
        public let remaining: UInt16
        public init(limit: UInt16, remaining: UInt16) {
            self.limit = limit; self.remaining = min(limit, remaining)
        }
    }
    public let challenge: Challenge
    public let allow: [Method]
    public let retrySeconds: UInt16?
    public let rateLimit: RateLimit?
    public let exampleCORS: Bool
    public let reviewedMarker: Bool
    public init(challenge: Challenge, allow: [Method] = [], retrySeconds: UInt16? = nil,
                rateLimit: RateLimit? = nil, exampleCORS: Bool = false, reviewedMarker: Bool = false) {
        self.challenge = challenge; self.allow = allow; self.retrySeconds = retrySeconds
        self.rateLimit = rateLimit; self.exampleCORS = exampleCORS; self.reviewedMarker = reviewedMarker
    }
}

/// Example host composition, not a drop-in installer. The caller declares the COMPLETE
/// reviewed stack before boot, explicitly replacing Vapor's two defaults. No app mutation here.
public enum HostErrorPolicy {
    public static func logger() -> Logger {
        // Deliberately suppress ambient free-text logs; export closed events separately.
        Logger(label: "host-policy") { _ in SwiftLogNoOpLogHandler() }
    }

    /// Use a dedicated sink logger with no inherited metadata. Its handler is host-owned.
    public static func loggingExporter(to dedicatedLogger: Logger) -> @Sendable (PublicErrorEvent) -> Void {
        { event in
            dedicatedLogger.info("host_policy_event", metadata: [
                "category": "\(event.category.rawValue)", "status": "\(event.status)",
                "request_id": "\(event.requestID.uuidString)",
            ])
        }
    }

    public static func pipeline(
        reviewed: [any Middleware],
        metadata: @escaping @Sendable (Request, Int) -> ApprovedFailureMetadata,
        export: @escaping @Sendable (PublicErrorEvent) -> Void
    ) -> Middlewares {
        var result = Middlewares()
        result.use(Boundary(metadata: metadata, export: export))
        for layer in reviewed { result.use(layer) }
        return result
    }

    /// Host audit exporter. Caller must use this request-scoped context inside the pipeline.
    /// Only two approved security events; no arbitrary status/message input.
    public static func auditDenied(authentication: Bool) {
        guard let context = Diagnostics.current else { return }
        context.export(.init(category: authentication ? .authenticationDenied : .auditDenied,
                             status: authentication ? 401 : 403, requestID: context.id))
    }

    private struct Diagnostics: Sendable {
        let id: UUID
        let export: @Sendable (PublicErrorEvent) -> Void
        @TaskLocal static var current: Diagnostics?
    }

    private struct Boundary: Middleware {
        let metadata: @Sendable (Request, Int) -> ApprovedFailureMetadata
        let export: @Sendable (PublicErrorEvent) -> Void
        func respond(to request: Request, chainingTo next: any Responder) async throws -> Response {
            let id = UUID() // Never echo a supplied correlation ID.
            return await Diagnostics.$current.withValue(.init(id: id, export: export)) {
                do {
                    let response = try await next.respond(to: request)
                    // Redirects require a separate reviewed destination policy; unsupported here.
                    if !(200..<300).contains(response.status.code) {
                        return failure(status: response.status.code, category: .returnedFailure, id: id, request: request)
                    }
                    return response // Successful host output remains trusted, including preflight.
                } catch is CancellationError {
                    return failure(status: 503, category: .cancelled, id: id, request: request)
                } catch let error as any AbortError {
                    return failure(status: error.status.code, category: .expectedHTTP, id: id, request: request)
                } catch is LiquidVaporError {
                    return failure(status: 500, category: .admission, id: id, request: request)
                } catch {
                    return failure(status: 500, category: .unexpected, id: id, request: request)
                }
            }
        }

        private func failure(status: Int, category: PublicErrorEvent.Category, id: UUID, request: Request) -> Response {
            let approved = metadata(request, status)
            let code: String
            let publicStatus: HTTPResponse.Status
            switch status {
            case 400: (publicStatus, code) = (.badRequest, "bad_request")
            case 401: (publicStatus, code) = (.unauthorized, "unauthorized")
            case 403: (publicStatus, code) = (.forbidden, "forbidden")
            case 404: (publicStatus, code) = (.notFound, "not_found")
            case 405 where !approved.allow.isEmpty: (publicStatus, code) = (.methodNotAllowed, "method_not_allowed")
            case 413: (publicStatus, code) = (.contentTooLarge, "content_too_large")
            case 415: (publicStatus, code) = (.unsupportedMediaType, "unsupported_media_type")
            case 429: (publicStatus, code) = (.tooManyRequests, "too_many_requests")
            case 503: (publicStatus, code) = (.serviceUnavailable, category == .cancelled ? "cancelled" : "service_unavailable")
            default: (publicStatus, code) = (.internalServerError, "internal_error")
            }
            let safeCategory: PublicErrorEvent.Category = publicStatus.code == 500 && category == .expectedHTTP
                ? .unexpected : category
            export(.init(category: safeCategory, status: publicStatus.code, requestID: id))
            var headers: HTTPFields = [.contentType: "application/json; charset=utf-8", .cacheControl: "no-store"]
            headers[.init("X-Request-ID")!] = id.uuidString
            if publicStatus.code == 401 {
                headers[.wwwAuthenticate] = approved.challenge == .basic ? "Basic realm=\"example\"" : "Bearer realm=\"example\""
            }
            if publicStatus.code == 405 {
                headers[.allow] = approved.allow.map(\.rawValue).joined(separator: ", ")
            }
            if publicStatus.code == 429 || publicStatus.code == 503, let seconds = approved.retrySeconds {
                headers[.retryAfter] = String(seconds)
            }
            if publicStatus.code == 429, let rate = approved.rateLimit {
                headers[.init("RateLimit-Limit")!] = String(rate.limit)
                headers[.init("RateLimit-Remaining")!] = String(rate.remaining)
            }
            if approved.exampleCORS {
                headers[.accessControlAllowOrigin] = "https://example.test"
                headers[.accessControlAllowMethods] = "GET, HEAD, OPTIONS"
                headers[.accessControlAllowHeaders] = "Authorization"
                headers[.vary] = "Origin"
            }
            if approved.reviewedMarker { headers[.init("X-Host-Reviewed")!] = "active" }
            return Response(status: publicStatus, headers: headers,
                            body: .init(string: "{\"error\":true,\"code\":\"\(code)\",\"request_id\":\"\(id.uuidString)\"}"))
        }
    }
}
