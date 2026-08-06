"""Structured JSON logging with request-id binding and secret redaction."""
from __future__ import annotations

import json
import logging
import re
import sys
import time
import uuid
from contextvars import ContextVar

from fastapi import FastAPI, Request

_request_id_ctx: ContextVar[str] = ContextVar("request_id", default="-")

_REDACT_KEYS = re.compile(r"(api[_-]?key|password|secret|token|authorization)", re.IGNORECASE)


class _RedactingFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(record.created)),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "request_id": _request_id_ctx.get(),
        }
        extra = getattr(record, "extra_fields", None)
        if extra:
            for k, v in extra.items():
                if _REDACT_KEYS.search(k):
                    payload[k] = "***redacted***"
                else:
                    payload[k] = v
        return json.dumps(payload, default=str)


def configure_logging(debug: bool) -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(_RedactingFormatter())
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(logging.DEBUG if debug else logging.INFO)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)


def log_event(logger: logging.Logger, level: int, message: str, **fields: object) -> None:
    logger.log(level, message, extra={"extra_fields": fields})


def get_request_id(request: Request) -> str:
    return getattr(request.state, "request_id", "-")


def register_request_id_middleware(app: FastAPI) -> None:
    @app.middleware("http")
    async def request_id_middleware(request: Request, call_next):
        rid = request.headers.get("X-Request-Id") or str(uuid.uuid4())
        request.state.request_id = rid
        token = _request_id_ctx.set(rid)
        start = time.monotonic()
        try:
            response = await call_next(request)
        finally:
            _request_id_ctx.reset(token)
        duration_ms = round((time.monotonic() - start) * 1000, 1)
        response.headers["X-Request-Id"] = rid
        log_event(
            get_logger("praxis.request"),
            logging.INFO,
            "request completed",
            method=request.method,
            path=request.url.path,
            status=response.status_code,
            duration_ms=duration_ms,
            request_id=rid,
        )
        return response
