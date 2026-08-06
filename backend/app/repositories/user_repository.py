"""All database access for users and refresh tokens lives here (CLAUDE.md §1 rule 7)."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_refresh_token
from app.models.user import RefreshToken, User


class UserRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def get_by_id(self, user_id: str) -> User | None:
        return self._db.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        stmt = select(User).where(User.email == email.lower())
        return self._db.scalar(stmt)

    def create(self, *, email: str, display_name: str, password_hash: str) -> User:
        user = User(email=email.lower(), display_name=display_name, password_hash=password_hash)
        self._db.add(user)
        self._db.commit()
        self._db.refresh(user)
        return user

    def mark_seeded(self, user: User) -> None:
        user.workspace_seeded = 1
        self._db.commit()


class RefreshTokenRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def create(self, *, user_id: str, family_id: str, token_hash: str, expires_at: str) -> RefreshToken:
        row = RefreshToken(user_id=user_id, family_id=family_id, token_hash=token_hash, expires_at=expires_at)
        self._db.add(row)
        self._db.commit()
        self._db.refresh(row)
        return row

    def get_by_token(self, raw_token: str) -> RefreshToken | None:
        token_hash = hash_refresh_token(raw_token)
        stmt = select(RefreshToken).where(RefreshToken.token_hash == token_hash)
        return self._db.scalar(stmt)

    def mark_used(self, row: RefreshToken, used_at: str) -> None:
        row.used_at = used_at
        self._db.commit()

    def revoke_family(self, family_id: str, revoked_at: str) -> None:
        stmt = select(RefreshToken).where(RefreshToken.family_id == family_id, RefreshToken.revoked_at.is_(None))
        for row in self._db.scalars(stmt):
            row.revoked_at = revoked_at
        self._db.commit()
