from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy.orm import DeclarativeBase
from ulid import ULID


class Base(DeclarativeBase):
    pass


def new_id() -> str:
    return str(ULID())


def utcnow_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
