"""The ONLY module permitted to read os.environ (enforced by scripts/verify.py)."""
from __future__ import annotations

import os
import re
import secrets
from functools import lru_cache

from dotenv import load_dotenv
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# pydantic-settings parses .env into the Settings object only — it never
# populates os.environ. discover_provider_keys() below scans the real
# process environment, so .env must also be loaded into it explicitly.
load_dotenv()

_KEY_PATTERN = re.compile(r"^(?P<provider>[A-Z0-9]+)_API_KEY(?:_(?P<index>\d+))?$")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Application
    praxis_env: str = Field(default="development", alias="PRAXIS_ENV")
    praxis_debug: bool = Field(default=False, alias="PRAXIS_DEBUG")
    praxis_host: str = Field(default="127.0.0.1", alias="PRAXIS_HOST")
    praxis_port: int = Field(default=8000, alias="PRAXIS_PORT")
    praxis_cors_origins: str = Field(default="http://localhost:5173", alias="PRAXIS_CORS_ORIGINS")
    praxis_timezone: str = Field(default="Asia/Kolkata", alias="PRAXIS_TIMEZONE")

    # Security
    praxis_jwt_secret: str = Field(alias="PRAXIS_JWT_SECRET")
    praxis_access_token_minutes: int = Field(default=10, alias="PRAXIS_ACCESS_TOKEN_MINUTES")
    praxis_refresh_token_days: int = Field(default=7, alias="PRAXIS_REFRESH_TOKEN_DAYS")
    praxis_cookie_secure: bool = Field(default=False, alias="PRAXIS_COOKIE_SECURE")
    praxis_cookie_samesite: str = Field(default="lax", alias="PRAXIS_COOKIE_SAMESITE")

    # Database
    praxis_database_url: str = Field(default="sqlite:///./praxis.db", alias="PRAXIS_DATABASE_URL")

    # Provider / models
    praxis_model_fast: str = Field(default="gemini-2.5-flash-lite,gemini-2.5-flash", alias="PRAXIS_MODEL_FAST")
    praxis_model_balanced: str = Field(default="gemini-2.5-flash,gemini-2.5-flash-lite", alias="PRAXIS_MODEL_BALANCED")
    praxis_provider_timeout_seconds: int = Field(default=30, alias="PRAXIS_PROVIDER_TIMEOUT_SECONDS")
    praxis_provider_max_retries: int = Field(default=2, alias="PRAXIS_PROVIDER_MAX_RETRIES")
    praxis_key_cooldown_seconds: int = Field(default=60, alias="PRAXIS_KEY_COOLDOWN_SECONDS")
    praxis_key_cooldown_max_seconds: int = Field(default=900, alias="PRAXIS_KEY_COOLDOWN_MAX_SECONDS")
    praxis_key_failures_before_cooldown: int = Field(default=3, alias="PRAXIS_KEY_FAILURES_BEFORE_COOLDOWN")

    # Connector
    praxis_connector: str = Field(default="simulated", alias="PRAXIS_CONNECTOR")
    praxis_workspace_label: str = Field(default="Demo Workspace", alias="PRAXIS_WORKSPACE_LABEL")
    praxis_seed_on_first_login: bool = Field(default=True, alias="PRAXIS_SEED_ON_FIRST_LOGIN")

    # Runtime tuning
    praxis_retrieval_top_k: int = Field(default=20, alias="PRAXIS_RETRIEVAL_TOP_K")
    praxis_retrieval_window_days: int = Field(default=21, alias="PRAXIS_RETRIEVAL_WINDOW_DAYS")
    praxis_context_char_budget: int = Field(default=24000, alias="PRAXIS_CONTEXT_CHAR_BUDGET")
    praxis_confidence_floor: float = Field(default=0.45, alias="PRAXIS_CONFIDENCE_FLOOR")
    praxis_undo_window_minutes: int = Field(default=30, alias="PRAXIS_UNDO_WINDOW_MINUTES")
    praxis_standing_decision_threshold: int = Field(default=2, alias="PRAXIS_STANDING_DECISION_THRESHOLD")

    praxis_score_entity_overlap: float = Field(default=0.35, alias="PRAXIS_SCORE_ENTITY_OVERLAP")
    praxis_score_recency: float = Field(default=0.25, alias="PRAXIS_SCORE_RECENCY")
    praxis_score_keyword: float = Field(default=0.20, alias="PRAXIS_SCORE_KEYWORD")
    praxis_score_participant: float = Field(default=0.15, alias="PRAXIS_SCORE_PARTICIPANT")
    praxis_score_thread: float = Field(default=0.05, alias="PRAXIS_SCORE_THREAD")

    # Confidence formula weights (ADR-012) — must sum to 1.0
    praxis_confidence_weight_sources: float = Field(default=0.35, alias="PRAXIS_CONFIDENCE_WEIGHT_SOURCES")
    praxis_confidence_weight_recency: float = Field(default=0.25, alias="PRAXIS_CONFIDENCE_WEIGHT_RECENCY")
    praxis_confidence_weight_validity: float = Field(default=0.25, alias="PRAXIS_CONFIDENCE_WEIGHT_VALIDITY")
    praxis_confidence_weight_standing: float = Field(default=0.15, alias="PRAXIS_CONFIDENCE_WEIGHT_STANDING")

    # Rate limits
    praxis_ratelimit_register: str = Field(default="5/15minutes", alias="PRAXIS_RATELIMIT_REGISTER")
    praxis_ratelimit_login: str = Field(default="10/15minutes", alias="PRAXIS_RATELIMIT_LOGIN")
    praxis_ratelimit_run_create: str = Field(default="20/hour", alias="PRAXIS_RATELIMIT_RUN_CREATE")
    praxis_ratelimit_default: str = Field(default="300/minute", alias="PRAXIS_RATELIMIT_DEFAULT")

    # Demo insurance
    praxis_replay_run: str | None = Field(default=None, alias="PRAXIS_REPLAY_RUN")

    @field_validator("praxis_jwt_secret")
    @classmethod
    def _reject_weak_secret(cls, v: str) -> str:
        if not v or v.startswith("CHANGE_ME") or len(v) < 32:
            raise ValueError(
                "PRAXIS_JWT_SECRET must be set to a random value of at least 32 characters. "
                "Generate one with: python -c \"import secrets; print(secrets.token_urlsafe(48))\""
            )
        return v

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.praxis_cors_origins.split(",") if o.strip()]

    @property
    def model_chain_fast(self) -> list[str]:
        return [m.strip() for m in self.praxis_model_fast.split(",") if m.strip()]

    @property
    def model_chain_balanced(self) -> list[str]:
        return [m.strip() for m in self.praxis_model_balanced.split(",") if m.strip()]


def discover_provider_keys() -> dict[str, list[str]]:
    """Scan the environment for <PROVIDER>_API_KEY[_n] and group by provider.

    This is the ONLY place key discovery happens (ADR-003). No key count is
    ever configured — adding GEMINI_API_KEY_47 requires no code change.
    """
    found: dict[str, list[tuple[int, str]]] = {}
    for name, value in os.environ.items():
        if not value:
            continue
        m = _KEY_PATTERN.match(name)
        if not m:
            continue
        provider = m.group("provider").lower()
        index = int(m.group("index") or 0)
        found.setdefault(provider, []).append((index, value))
    return {
        provider: [v for _, v in sorted(pairs, key=lambda p: p[0])]
        for provider, pairs in found.items()
    }


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]


def generate_dev_secret() -> str:
    """Convenience for local bootstrap only — never used at runtime."""
    return secrets.token_urlsafe(48)
