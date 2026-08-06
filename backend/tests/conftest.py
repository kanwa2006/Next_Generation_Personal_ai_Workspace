from __future__ import annotations

import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

os.environ.setdefault("PRAXIS_JWT_SECRET", "test-secret-test-secret-test-secret-1234567890")
os.environ.setdefault("PRAXIS_DATABASE_URL", "sqlite:///:memory:")
# Tests must be hermetic regardless of a developer's local backend/.env
# (real env vars outrank the dotenv source in pydantic-settings).
os.environ["PRAXIS_DEBUG"] = "false"

from app.connectors.simulated.connector import SimulatedConnector  # noqa: E402
from app.core.config import get_settings  # noqa: E402
from app.core.ratelimit import limiter  # noqa: E402
from app.db.base import Base  # noqa: E402
from app.main import create_app  # noqa: E402
from app.providers.keypool import KeyPool  # noqa: E402
from app.providers.manager import ProviderManager  # noqa: E402
from app.runtime.engine import RunEngine  # noqa: E402
from app.runtime.events import EventBus  # noqa: E402
from app import models  # noqa: E402,F401


@pytest.fixture(autouse=True)
def _reset_rate_limiter():
    # The Limiter is a module-level singleton; without a reset, request
    # counts accumulate across tests that share the TestClient's fake IP.
    limiter.reset()
    yield


@pytest.fixture()
def engine():
    # StaticPool keeps a single shared connection alive so the in-memory DB
    # survives across threads — TestClient's requests run on a worker thread
    # distinct from the fixture's setup thread.
    eng = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )

    @event.listens_for(eng, "connect")
    def _fk(dbapi_connection, _record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(eng)
    yield eng
    eng.dispose()


@pytest.fixture()
def db_session(engine):
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    session = SessionLocal()
    yield session
    session.close()


@pytest.fixture()
def app(engine):
    get_settings.cache_clear()
    application = create_app()

    class _StaticSessionCtx:
        def __init__(self, eng):
            self.engine = eng
            self.SessionLocal = sessionmaker(bind=eng, autoflush=False, autocommit=False, expire_on_commit=False)

        def get_db(self):
            db = self.SessionLocal()
            try:
                yield db
            finally:
                db.close()

    application.state.session_ctx = _StaticSessionCtx(engine)
    settings = get_settings()
    application.state.provider_manager = ProviderManager(settings, KeyPool([]))
    application.state.connector = SimulatedConnector(label=settings.praxis_workspace_label)
    application.state.event_bus = EventBus()
    application.state.background_tasks = set()
    application.state.engine = RunEngine(
        session_ctx=application.state.session_ctx,
        provider_manager=application.state.provider_manager,
        connector=application.state.connector,
        event_bus=application.state.event_bus,
        settings=settings,
    )
    yield application


@pytest.fixture()
def client(app):
    return TestClient(app)
