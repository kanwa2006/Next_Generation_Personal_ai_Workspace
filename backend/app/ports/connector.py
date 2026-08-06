"""WorkspaceConnector port (ADR-006). The sole authority on reversibility and on
what action kinds exist — never inferred by the model."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal, Protocol

ItemKind = Literal["email", "event", "document", "note", "task"]
Reversibility = Literal["reversible", "time_boxed", "irreversible"]


@dataclass
class SourceItem:
    id: str
    kind: ItemKind
    title: str
    body: str | None
    participants: list[dict]
    occurred_at: datetime
    thread_key: str | None
    meta: dict = field(default_factory=dict)


@dataclass
class ActionCapability:
    kind: str
    reversibility: Reversibility
    supported: bool = True


@dataclass
class ConnectorCapabilities:
    label: str
    actions: dict[str, ActionCapability]

    def get(self, kind: str) -> ActionCapability | None:
        return self.actions.get(kind)


@dataclass
class Action:
    id: str
    kind: str
    payload: dict


@dataclass
class ExecutionResult:
    status: Literal["done", "failed"]
    result: dict
    undo_token: str | None = None
    undo_expires_at: datetime | None = None
    error_code: str | None = None
    error_message: str | None = None


class WorkspaceConnector(Protocol):
    def capabilities(self) -> ConnectorCapabilities: ...

    def fetch(self, user_id: str, since: datetime, kinds: list[ItemKind]) -> list[SourceItem]: ...

    def execute(self, user_id: str, action: Action) -> ExecutionResult: ...

    def undo(self, user_id: str, undo_token: str) -> None: ...
