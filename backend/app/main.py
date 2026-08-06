from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.api.v1 import router as api_v1_router
from app.core.config import discover_provider_keys, get_settings
from app.core.errors import register_error_handlers
from app.core.logging import configure_logging, get_logger, log_event, register_request_id_middleware
from app.core.ratelimit import limiter
from app.db.base import Base
from app.db.session import SessionContext
from app.providers.keypool import KeyPool
from app.providers.manager import ProviderManager
from app.runtime.engine import RunEngine
from app.runtime.events import EventBus

logger = get_logger("praxis.main")


def _security_headers_middleware(app: FastAPI) -> None:
    @app.middleware("http")
    async def add_security_headers(request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; connect-src 'self'"
        )
        return response


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    configure_logging(settings.praxis_debug)

    session_ctx = SessionContext(settings)
    app.state.session_ctx = session_ctx

    discovered = discover_provider_keys()
    gemini_keys = discovered.get("gemini", [])
    keypool = KeyPool(
        gemini_keys,
        base_cooldown_seconds=settings.praxis_key_cooldown_seconds,
        max_cooldown_seconds=settings.praxis_key_cooldown_max_seconds,
        failures_before_cooldown=settings.praxis_key_failures_before_cooldown,
    )
    provider_manager = ProviderManager(settings, keypool)
    app.state.provider_manager = provider_manager

    reachable = await provider_manager.probe()
    log_event(logger, logging.INFO, "provider probe complete", **{"models": reachable})

    if settings.praxis_connector == "simulated":
        from app.connectors.simulated.connector import SimulatedConnector
        app.state.connector = SimulatedConnector(label=settings.praxis_workspace_label)
    else:
        raise RuntimeError(f"Unknown connector: {settings.praxis_connector}")

    app.state.event_bus = EventBus()
    app.state.background_tasks = set()
    app.state.engine = RunEngine(
        session_ctx=session_ctx,
        provider_manager=provider_manager,
        connector=app.state.connector,
        event_bus=app.state.event_bus,
        settings=settings,
    )

    log_event(logger, logging.INFO, "praxis backend started", env=settings.praxis_env)
    yield
    for task in list(app.state.background_tasks):
        task.cancel()
    session_ctx.engine.dispose()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="Praxis API", version="0.1.0", lifespan=lifespan, debug=settings.praxis_debug)

    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    register_error_handlers(app)
    register_request_id_middleware(app)
    _security_headers_middleware(app)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_v1_router)
    return app


app = create_app()
