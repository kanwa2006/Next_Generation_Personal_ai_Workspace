"""Auth business logic (ADR-004). Routes delegate here; nothing lives in routes."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.errors import EmailTakenError, InvalidCredentialsError, TokenReuseDetectedError
from app.core.security import (
    generate_refresh_token,
    hash_password,
    hash_refresh_token,
    issue_access_token,
    new_family_id,
    verify_password,
)
from app.models.user import User
from app.repositories.user_repository import RefreshTokenRepository, UserRepository


class AuthService:
    def __init__(self, db: Session, settings: Settings) -> None:
        self._users = UserRepository(db)
        self._tokens = RefreshTokenRepository(db)
        self._settings = settings

    def register(self, *, email: str, password: str, display_name: str) -> tuple[User, str, str]:
        if self._users.get_by_email(email) is not None:
            raise EmailTakenError()
        user = self._users.create(email=email, display_name=display_name, password_hash=hash_password(password))
        access_token = issue_access_token(user.id, self._settings)
        refresh_token, _ = self._issue_refresh_token(user.id, new_family_id())
        return user, access_token, refresh_token

    def login(self, *, email: str, password: str) -> tuple[User, str, str]:
        user = self._users.get_by_email(email)
        password_hash = user.password_hash if user else None
        if not verify_password(password, password_hash) or user is None:
            raise InvalidCredentialsError()
        access_token = issue_access_token(user.id, self._settings)
        refresh_token, _ = self._issue_refresh_token(user.id, new_family_id())
        return user, access_token, refresh_token

    def refresh(self, raw_refresh_token: str) -> tuple[User, str, str]:
        row = self._tokens.get_by_token(raw_refresh_token)
        now = datetime.now(timezone.utc)
        if row is None:
            raise InvalidCredentialsError("Please sign in again.")
        if row.revoked_at is not None:
            raise TokenReuseDetectedError()
        if row.used_at is not None:
            # Reuse of an already-rotated token — revoke the whole family (ADR-004).
            self._tokens.revoke_family(row.family_id, now.isoformat())
            raise TokenReuseDetectedError()
        if datetime.fromisoformat(row.expires_at) < now:
            raise InvalidCredentialsError("Please sign in again.")

        self._tokens.mark_used(row, now.isoformat())
        user = self._users.get_by_id(row.user_id)
        if user is None:
            raise InvalidCredentialsError("Please sign in again.")
        access_token = issue_access_token(user.id, self._settings)
        new_refresh_token, _ = self._issue_refresh_token(user.id, row.family_id)
        return user, access_token, new_refresh_token

    def logout(self, raw_refresh_token: str) -> None:
        row = self._tokens.get_by_token(raw_refresh_token)
        if row is not None:
            self._tokens.revoke_family(row.family_id, datetime.now(timezone.utc).isoformat())

    def _issue_refresh_token(self, user_id: str, family_id: str) -> tuple[str, str]:
        raw = generate_refresh_token()
        expires_at = datetime.now(timezone.utc) + timedelta(days=self._settings.praxis_refresh_token_days)
        self._tokens.create(
            user_id=user_id,
            family_id=family_id,
            token_hash=hash_refresh_token(raw),
            expires_at=expires_at.isoformat(),
        )
        return raw, family_id
