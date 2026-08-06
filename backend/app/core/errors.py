"""Centralised error taxonomy (ADR-013). One base exception, one response envelope.

Every user-facing message states what happened, what still worked, and what to
do next — never a stack trace, exception class, SQL, or provider detail.
"""
from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.logging import get_request_id


class AppError(Exception):
    code: str = "INTERNAL_ERROR"
    http_status: int = 500
    default_message: str = "Something went wrong on our side. Your data is safe."

    def __init__(self, message: str | None = None, *, detail: dict | None = None) -> None:
        self.message = message or self.default_message
        self.detail = detail
        super().__init__(self.message)


class ValidationAppError(AppError):
    code = "VALIDATION_ERROR"
    http_status = 422
    default_message = "Some of the information provided isn't valid."


class AuthError(AppError):
    code = "AUTH_ERROR"
    http_status = 401
    default_message = "Please sign in again."


class InvalidCredentialsError(AuthError):
    code = "INVALID_CREDENTIALS"
    default_message = "That email or password isn't right."


class TokenReuseDetectedError(AuthError):
    code = "TOKEN_REUSE_DETECTED"
    default_message = "Your session looked unsafe, so we signed you out everywhere. Please sign in again."


class ForbiddenError(AppError):
    code = "FORBIDDEN"
    http_status = 403
    default_message = "You don't have access to that."


class NotFoundError(AppError):
    code = "NOT_FOUND"
    http_status = 404
    default_message = "That's no longer here."


class ConflictError(AppError):
    code = "CONFLICT"
    http_status = 409
    default_message = "This changed while you were deciding."


class DecisionTooLateError(ConflictError):
    code = "DECISION_TOO_LATE"
    default_message = "That action has already moved on — you can't decide on it anymore."


class NotApprovedError(ConflictError):
    code = "NOT_APPROVED"
    default_message = "That action wasn't approved, so it can't run."


class UndoExpiredError(ConflictError):
    code = "UNDO_EXPIRED"
    default_message = "The window to undo that action has passed."


class NotReversibleError(ConflictError):
    code = "NOT_REVERSIBLE"
    default_message = "That action can't be undone."


class CannotCancelError(ConflictError):
    code = "CANNOT_CANCEL"
    default_message = "This run is already executing and can't be cancelled."


class EmailTakenError(ConflictError):
    code = "EMAIL_TAKEN"
    default_message = "An account with that email already exists."


class RateLimitAppError(AppError):
    code = "RATE_LIMITED"
    http_status = 429
    default_message = "Too many requests — please try again in a moment."


class ProviderTransientError(AppError):
    code = "PROVIDER_TRANSIENT"
    http_status = 503
    default_message = "Praxis is having trouble reaching its reasoning service. Retrying."


class ProviderQuotaError(AppError):
    code = "PROVIDER_QUOTA"
    http_status = 503
    default_message = "Praxis is rotating to another available key."


class ProviderFatalError(AppError):
    code = "PROVIDER_FATAL"
    http_status = 502
    default_message = "Praxis can't reach its reasoning service right now. Your workspace and history are safe."


class ConnectorError(AppError):
    code = "CONNECTOR_ERROR"
    http_status = 502
    default_message = "Couldn't reach one of your sources. Here's what did work."


class ApprovalViolationError(AppError):
    """Tripwire: reaching this means a bug in the core promise of the product."""
    code = "APPROVAL_VIOLATION"
    http_status = 409
    default_message = "That action wasn't approved."


class ExecutionAppError(AppError):
    code = "EXECUTION_ERROR"
    http_status = 200
    default_message = "That action didn't complete."


class ConfigurationError(AppError):
    """Never raised at request time — only at startup."""
    code = "CONFIGURATION_ERROR"
    http_status = 500
    default_message = "Praxis is misconfigured and cannot start."


def _envelope(code: str, message: str, request: Request, detail: dict | None = None) -> dict:
    return {
        "error": {
            "code": code,
            "message": message,
            "detail": detail,
            "request_id": get_request_id(request),
        }
    }


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.http_status,
            content=_envelope(exc.code, exc.message, request, exc.detail),
        )

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_exception(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        code = "NOT_FOUND" if exc.status_code == 404 else "HTTP_ERROR"
        message = "That's no longer here." if exc.status_code == 404 else "The request could not be completed."
        return JSONResponse(status_code=exc.status_code, content=_envelope(code, message, request))

    @app.exception_handler(Exception)
    async def handle_unexpected(request: Request, exc: Exception) -> JSONResponse:
        # PRAXIS_DEBUG never controls this handler's user-facing output — no traceback ever leaves the process.
        return JSONResponse(
            status_code=500,
            content=_envelope(
                "INTERNAL_ERROR",
                "Something went wrong on our side. Your data is safe.",
                request,
            ),
        )
