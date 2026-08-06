"""ProviderManager: model chains, key rotation, retry, fallback (ADR-003).

This is the only implementation of the LLMProvider port shipped in the MVP.
Runtime stages depend on the port, never on this class or on google-genai.
"""
from __future__ import annotations

import json
import logging

from app.core.config import Settings
from app.core.errors import ProviderFatalError, ProviderQuotaError, ProviderTransientError
from app.core.logging import get_logger, log_event
from app.ports.llm import Completion, ModelTier
from app.providers.gemini import GeminiTransport
from app.providers.keypool import KeyPool

logger = get_logger("praxis.provider.manager")

_QUOTA_MARKERS = ("429", "quota", "resource_exhausted")
_AUTH_MARKERS = ("401", "403", "invalid api key", "permission_denied", "unauthenticated")


def _classify(error: Exception) -> str:
    text = str(error).lower()
    if any(m in text for m in _AUTH_MARKERS):
        return "invalid"
    if any(m in text for m in _QUOTA_MARKERS):
        return "quota"
    return "transient"


class ProviderManager:
    def __init__(self, settings: Settings, keypool: KeyPool) -> None:
        self._settings = settings
        self._pool = keypool
        self._chains: dict[ModelTier, list[str]] = {
            "fast": list(settings.model_chain_fast),
            "balanced": list(settings.model_chain_balanced),
        }
        self._unreachable: set[str] = set()

    async def probe(self) -> dict[str, list[str]]:
        """Startup probe: intersect configured chains with what's reachable.
        Never raises — an unreachable model is dropped with a warning, and
        the app starts anyway (we ask what exists rather than assume it)."""
        try:
            slot = self._pool.acquire()
        except RuntimeError:
            return {tier: [] for tier in self._chains}
        transport = GeminiTransport(slot, timeout_seconds=self._settings.praxis_provider_timeout_seconds)
        reachable = await transport.list_reachable_models()
        if reachable:
            for tier, chain in self._chains.items():
                for model in chain:
                    if model not in reachable:
                        self._unreachable.add(model)
                        log_event(
                            logger, logging.WARNING,
                            "configured model unreachable at startup — dropping from chain",
                            tier=tier, model=model,
                        )
        return {
            tier: [m for m in chain if m not in self._unreachable]
            for tier, chain in self._chains.items()
        }

    def _effective_chain(self, tier: ModelTier) -> list[str]:
        chain = [m for m in self._chains[tier] if m not in self._unreachable]
        return chain or self._chains[tier]  # degrade gracefully, never to an empty chain

    async def complete(
        self, *, system: str, messages: list[dict[str, str]], schema: dict, tier: ModelTier
    ) -> Completion:
        chain = self._effective_chain(tier)
        last_error: Exception | None = None
        retries = 0
        max_retries = self._settings.praxis_provider_max_retries

        for model in chain:
            attempts_for_model = 0
            while attempts_for_model <= max_retries:
                try:
                    slot = self._pool.acquire()
                except RuntimeError as exc:
                    raise ProviderFatalError(
                        "Praxis can't reach its reasoning service right now. Your workspace and history are safe."
                    ) from exc

                transport = GeminiTransport(slot, timeout_seconds=self._settings.praxis_provider_timeout_seconds)
                try:
                    text = await transport.generate(model=model, system=system, messages=messages, schema=schema)
                    self._pool.report_success(slot)
                    return Completion(
                        text=text, model=model, key_index=slot.index,
                        input_tokens=0, output_tokens=0, retries=retries,
                    )
                except Exception as exc:  # noqa: BLE001 — classified below
                    last_error = exc
                    kind = _classify(exc)
                    if kind == "invalid":
                        self._pool.report_invalid(slot, str(exc))
                    elif kind == "quota":
                        self._pool.report_quota_exceeded(slot)
                    else:
                        self._pool.report_transient_failure(slot, str(exc))
                    retries += 1
                    attempts_for_model += 1
                    # Try the next key immediately — rotation is invisible to the caller.
                    continue

        raise ProviderFatalError(
            "Praxis can't reach its reasoning service right now. Your workspace and history are safe."
        ) from last_error

    def health(self) -> dict:
        return {
            "provider": "gemini",
            "models": {tier: self._effective_chain(tier) for tier in self._chains},
            "unreachable_models": sorted(self._unreachable),
            "keys": self._pool.health(),
        }

    def is_available(self) -> bool:
        return self._pool.usable_count() > 0
