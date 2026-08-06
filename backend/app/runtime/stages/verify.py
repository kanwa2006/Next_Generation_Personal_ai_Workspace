"""VERIFY ⚙ — confirm the intended change actually happened. No model call.

MVP simplification: SimulatedConnector's execute() result is authoritative
(it genuinely mutates the workspace), so verification here confirms the
execution's own reported outcome rather than re-reading a separately fetched
artifact. The distinct step still exists so a future connector can plug in a
real re-read without changing the contract."""
from __future__ import annotations

from app.models.decision import Execution
from app.repositories.decision_repository import ExecutionRepository


class VerifyStage:
    def __init__(self, execution_repo: ExecutionRepository) -> None:
        self._executions = execution_repo

    def verify(self, execution: Execution) -> str | None:
        verification = "verified" if execution.status == "done" else None
        self._executions.finish(execution, verification=verification)
        return verification
