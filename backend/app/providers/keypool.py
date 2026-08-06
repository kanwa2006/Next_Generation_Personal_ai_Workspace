"""Automatic key discovery, round-robin selection, health, cooldown, recovery.

ADR-003. Adding GEMINI_API_KEY_47 to .env requires zero code changes — this
module discovers keys by pattern at startup and never assumes a fixed count.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum

from app.core.logging import get_logger, log_event
import logging

logger = get_logger("praxis.provider.keypool")


class KeyState(str, Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    COOLING = "cooling"
    DISABLED = "disabled"


@dataclass
class KeySlot:
    index: int
    value: str
    state: KeyState = KeyState.HEALTHY
    consecutive_failures: int = 0
    cooldown_until: float = 0.0
    cooldown_seconds: int = 0
    requests: int = 0
    failures: int = 0
    last_error: str | None = None

    def health_view(self) -> dict:
        remaining = max(0.0, self.cooldown_until - time.time())
        return {
            "index": self.index,
            "state": self.state.value,
            "requests": self.requests,
            "failures": self.failures,
            "cooldown_remaining_s": round(remaining, 1) if self.state == KeyState.COOLING else 0,
            "last_error": self.last_error,
        }


class KeyPool:
    def __init__(
        self,
        keys: list[str],
        *,
        base_cooldown_seconds: int = 60,
        max_cooldown_seconds: int = 900,
        failures_before_cooldown: int = 3,
    ) -> None:
        if not keys:
            # The app still starts — reasoning is simply unavailable until a
            # key is added to .env (no restart-worthy code path; ProviderFatalError
            # surfaces the first time a stage actually needs the model).
            log_event(
                logger, logging.WARNING,
                "no provider API keys discovered — add GEMINI_API_KEY(_n) to .env to enable reasoning",
            )
        self._slots = [KeySlot(index=i + 1, value=v) for i, v in enumerate(keys)]
        self._cursor = 0
        self._base_cooldown = base_cooldown_seconds
        self._max_cooldown = max_cooldown_seconds
        self._failures_before_cooldown = failures_before_cooldown

    def _reconcile(self, slot: KeySlot) -> None:
        if slot.state == KeyState.COOLING and time.time() >= slot.cooldown_until:
            slot.state = KeyState.HEALTHY
            slot.consecutive_failures = 0
            log_event(logger, logging.INFO, "key recovered from cooldown", key_index=slot.index)

    def acquire(self) -> KeySlot:
        """Round-robin over healthy/degraded slots. Raises if none are usable."""
        n = len(self._slots)
        for slot in self._slots:
            self._reconcile(slot)
        for _ in range(n):
            slot = self._slots[self._cursor % n]
            self._cursor += 1
            if slot.state in (KeyState.HEALTHY, KeyState.DEGRADED):
                slot.requests += 1
                return slot
        raise RuntimeError("All provider keys are cooling down or disabled.")

    def report_success(self, slot: KeySlot) -> None:
        slot.consecutive_failures = 0
        slot.state = KeyState.HEALTHY
        slot.last_error = None

    def report_transient_failure(self, slot: KeySlot, error: str) -> None:
        slot.failures += 1
        slot.consecutive_failures += 1
        slot.last_error = error
        if slot.consecutive_failures >= self._failures_before_cooldown:
            self._enter_cooldown(slot)
        else:
            slot.state = KeyState.DEGRADED
        log_event(logger, logging.WARNING, "key transient failure", key_index=slot.index, error=error)

    def report_quota_exceeded(self, slot: KeySlot) -> None:
        slot.failures += 1
        slot.last_error = "quota"
        self._enter_cooldown(slot)
        log_event(logger, logging.WARNING, "key quota exceeded, cooling down", key_index=slot.index)

    def report_invalid(self, slot: KeySlot, error: str) -> None:
        slot.state = KeyState.DISABLED
        slot.last_error = error
        log_event(
            logger, logging.ERROR,
            "key disabled — invalid credentials, check .env for a typo",
            key_index=slot.index, error=error,
        )

    def _enter_cooldown(self, slot: KeySlot) -> None:
        exponent = slot.consecutive_failures
        seconds = min(self._base_cooldown * (2 ** max(0, exponent - 1)), self._max_cooldown)
        slot.cooldown_seconds = seconds
        slot.cooldown_until = time.time() + seconds
        slot.state = KeyState.COOLING

    def usable_count(self) -> int:
        for slot in self._slots:
            self._reconcile(slot)
        return sum(1 for s in self._slots if s.state in (KeyState.HEALTHY, KeyState.DEGRADED))

    def health(self) -> list[dict]:
        for slot in self._slots:
            self._reconcile(slot)
        return [s.health_view() for s in self._slots]
