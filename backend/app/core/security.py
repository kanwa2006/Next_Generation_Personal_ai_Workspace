"""Password hashing (Argon2id) and JWT issuance/verification (ADR-004)."""
from __future__ import annotations

import hashlib
import secrets
import time
from dataclasses import dataclass

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

from app.core.config import Settings

_hasher = PasswordHasher()

# A fixed dummy hash so login timing is constant whether or not the email exists.
_DUMMY_HASH = _hasher.hash("praxis-dummy-password-for-constant-time-verification")


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str | None) -> bool:
    """Verifies against a dummy hash when password_hash is None, to avoid
    leaking account existence through response timing."""
    target = password_hash or _DUMMY_HASH
    try:
        _hasher.verify(target, password)
        return password_hash is not None
    except VerifyMismatchError:
        return False


@dataclass(frozen=True)
class AccessTokenClaims:
    sub: str
    exp: int


def issue_access_token(user_id: str, settings: Settings) -> str:
    now = int(time.time())
    payload = {
        "sub": user_id,
        "iat": now,
        "exp": now + settings.praxis_access_token_minutes * 60,
        "type": "access",
    }
    return jwt.encode(payload, settings.praxis_jwt_secret, algorithm="HS256")


def decode_access_token(token: str, settings: Settings) -> AccessTokenClaims:
    payload = jwt.decode(token, settings.praxis_jwt_secret, algorithms=["HS256"])
    if payload.get("type") != "access":
        raise jwt.InvalidTokenError("not an access token")
    return AccessTokenClaims(sub=payload["sub"], exp=payload["exp"])


def generate_refresh_token() -> str:
    """Opaque random token. Only its hash is ever persisted."""
    return secrets.token_urlsafe(48)


def hash_refresh_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def new_family_id() -> str:
    return secrets.token_urlsafe(16)
