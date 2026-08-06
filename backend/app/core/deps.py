"""FastAPI dependencies: DB session, current user, provider manager, connector."""
from __future__ import annotations

from collections.abc import Generator
from typing import TYPE_CHECKING

import jwt
from fastapi import Depends, Header, Request
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.errors import AuthError
from app.core.security import decode_access_token
from app.models.user import User

if TYPE_CHECKING:
    from app.providers.manager import ProviderManager
    from app.ports.connector import WorkspaceConnector


def get_db(request: Request) -> Generator[Session, None, None]:
    yield from request.app.state.session_ctx.get_db()


def get_provider_manager(request: Request) -> "ProviderManager":
    return request.app.state.provider_manager


def get_connector(request: Request) -> "WorkspaceConnector":
    return request.app.state.connector


def get_current_user(
    authorization: str | None = Header(default=None),
    settings: Settings = Depends(get_settings),
    db: Session = Depends(get_db),
) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise AuthError("Please sign in to continue.")
    token = authorization.removeprefix("Bearer ").strip()
    try:
        claims = decode_access_token(token, settings)
    except jwt.ExpiredSignatureError:
        raise AuthError("Your session expired. Please sign in again.")
    except jwt.InvalidTokenError:
        raise AuthError("Please sign in again.")
    user = db.get(User, claims.sub)
    if user is None:
        raise AuthError("Please sign in again.")
    return user
