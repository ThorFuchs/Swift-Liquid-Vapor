// SPDX-License-Identifier: Apache-2.0
import Foundation
import HTTPTypes
import LiquidVapor
import Logging
import Vapor

/// A host-owned, closed event schema. No Error, Request, metadata bag or free text.
public struct PublicErrorEvent: Encodable, Sendable {
    public enum Category: String, Encodable, Sendable {
        case expectedHTTP = "expected_http"
        case cancelled, admission, unexpected, returnedFailure = "returned_failure"
    }
    public let category: Category
    public let status: Int
    public let requestID: UUID
}

/// Example policy only. Installing it is an explicit hosting-application decision.
/// Does not modify the adapter, render semantics, or a process-global logger.
public enum HostErrorPolicy {
    public static func logger() -> Logger {
        // Arbitrary framework messages/metadata/errors never reach the external sink.
        // Host operational observability is the separate closed event schema below.
        Logger(label: "host-policy") { _ in SwiftLogNoOpLogHandler() }
    }

    public static func install(
        on app: Application,
        export: @escaping @Sendable (PublicErrorEvent) -> Void
    ) {
        // Replace BOTH default route logging and the default error serializer.
        // This must happen before boot/serving; adding a wrapper after them is unsafe.
        app.middleware = .init()
        app.middleware.use(Boundary(export: export))
        // Hosts add reviewed auth/session middleware INSIDE this boundary afterward.
    }

    private struct Boundary: Middleware {
        let export: @Sendable (PublicErrorEvent) -> Void

        func respond(to request: Request, chainingTo next: any Responder) async throws -> Response {
            // Never trust or echo a caller's correlation ID (including a valid UUID).
            let id = UUID()
            do {
                let response = try await next.respond(to: request)
                // Also cover handlers/middleware returning an already serialized failure.
                if response.status.code >= 400 {
                    return failure(status: response.status.code, category: .returnedFailure, id: id)
                }
                return response
            } catch is CancellationError {
                return failure(status: 503, category: .cancelled, id: id)
            } catch let error as any AbortError {
                // Read ONLY status; never inspect reason, source, headers or description.
                return failure(status: error.status.code, category: .expectedHTTP, id: id)
            } catch is LiquidVaporError {
                return failure(status: 500, category: .admission, id: id)
            } catch {
                // Unknown future errors fail closed without string matching/redaction.
                return failure(status: 500, category: .unexpected, id: id)
            }
        }

        private func failure(status: Int, category: PublicErrorEvent.Category, id: UUID) -> Response {
            let code: String
            let publicStatus: HTTPResponse.Status
            // Explicit host HTTP contract. Unknown statuses are operational failures.
            switch status {
            case 400: (publicStatus, code) = (.badRequest, "bad_request")
            case 401: (publicStatus, code) = (.unauthorized, "unauthorized")
            case 403: (publicStatus, code) = (.forbidden, "forbidden")
            case 404: (publicStatus, code) = (.notFound, "not_found")
            case 413: (publicStatus, code) = (.contentTooLarge, "content_too_large")
            case 415: (publicStatus, code) = (.unsupportedMediaType, "unsupported_media_type")
            case 429: (publicStatus, code) = (.tooManyRequests, "too_many_requests")
            case 503 where category == .cancelled: (publicStatus, code) = (.serviceUnavailable, "cancelled")
            default: (publicStatus, code) = (.internalServerError, "internal_error")
            }
            let safeCategory: PublicErrorEvent.Category = publicStatus.code == 500 && category == .expectedHTTP
                ? .unexpected : category
            export(.init(category: safeCategory, status: publicStatus.code, requestID: id))
            var headers: HTTPFields = [.contentType: "application/json; charset=utf-8", .cacheControl: "no-store"]
            headers[.init("X-Request-ID")!] = id.uuidString
            if publicStatus.code == 401 {
                headers[.wwwAuthenticate] = "Bearer realm=\"example\""
            }
            // Both interpolations are generated/closed values, never user/error text.
            return Response(status: publicStatus, headers: headers,
                            body: .init(string: "{\"error\":true,\"code\":\"\(code)\",\"request_id\":\"\(id.uuidString)\"}"))
        }
    }
}
