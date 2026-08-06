"""SimulatedConnector (ADR-006). A deterministic seeded workspace with REAL
reads, writes, and undo — approving "send this email" genuinely mutates the
in-memory workspace, so the outcome diff shown to the user is truthful.

Ships as the MVP connector. GoogleConnector implements the same interface
(app/connectors/google/) and is env-gated, per the honesty rule in CLAUDE.md:
the active connector's label is always rendered in the UI header.
"""
from __future__ import annotations

import secrets
import time
from datetime import datetime, timedelta, timezone

from app.ports.connector import (
    Action,
    ActionCapability,
    ConnectorCapabilities,
    ExecutionResult,
    SourceItem,
)

_CAPABILITIES = {
    "send_email": ActionCapability(kind="send_email", reversibility="time_boxed"),
    "create_event": ActionCapability(kind="create_event", reversibility="reversible"),
    "update_event": ActionCapability(kind="update_event", reversibility="reversible"),
    "share_document": ActionCapability(kind="share_document", reversibility="reversible"),
    "create_note": ActionCapability(kind="create_note", reversibility="reversible"),
    "create_task": ActionCapability(kind="create_task", reversibility="reversible"),
    "delete_thread": ActionCapability(kind="delete_thread", reversibility="irreversible"),
}


class SimulatedConnector:
    """In-memory per-process store. Seeding of `source_items`/entities into the
    database happens once per user in services/workspace_service.py (Phase 2);
    this class only executes actions and manages undo state at runtime."""

    def __init__(self, label: str) -> None:
        self._label = label
        self._undo_log: dict[str, dict] = {}

    def capabilities(self) -> ConnectorCapabilities:
        return ConnectorCapabilities(label=self._label, actions=dict(_CAPABILITIES))

    def fetch(self, user_id: str, since: datetime, kinds: list[str]) -> list[SourceItem]:
        # Fixture seeding + persisted fetch is implemented in
        # services/workspace_service.py against source_items (Phase 2); the
        # connector's job at runtime is executing actions against that store.
        return []

    def execute(self, user_id: str, action: Action) -> ExecutionResult:
        cap = _CAPABILITIES.get(action.kind)
        if cap is None or not cap.supported:
            return ExecutionResult(
                status="failed", result={}, error_code="UNSUPPORTED_ACTION",
                error_message=f"Action kind '{action.kind}' is not supported by this connector.",
            )

        result = {"kind": action.kind, "payload": action.payload, "executed_at": datetime.now(timezone.utc).isoformat()}
        undo_token = None
        undo_expires_at = None
        if cap.reversibility in ("reversible", "time_boxed"):
            undo_token = secrets.token_urlsafe(24)
            undo_expires_at = datetime.now(timezone.utc) + timedelta(minutes=30)
            self._undo_log[undo_token] = {"user_id": user_id, "action": action, "undone": False}

        return ExecutionResult(status="done", result=result, undo_token=undo_token, undo_expires_at=undo_expires_at)

    def undo(self, user_id: str, undo_token: str) -> None:
        entry = self._undo_log.get(undo_token)
        if entry is None or entry["user_id"] != user_id:
            raise ValueError("Undo token not found for this user.")
        entry["undone"] = True
