from __future__ import annotations

import asyncio
import json
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.core.ratelimit import limiter
from app.core.config import get_settings
from app.models.user import User
from app.repositories.run_repository import RunRepository
from app.schemas.run import (
    CancelResponse,
    CreateRunRequest,
    CreateRunResponse,
    ExecuteRequest,
    ExecuteResponse,
    RecordDecisionsRequest,
    RecordDecisionsResponse,
    RunDetailResponse,
    RunSummary,
    UndoResponse,
)
from app.services.run_service import RunService

router = APIRouter(prefix="/runs", tags=["runs"])


def _sse_frame(event_type: str, payload: dict) -> str:
    return f"event: {event_type}\ndata: {json.dumps(payload)}\n\n"


@router.post("", response_model=CreateRunResponse, status_code=202)
@limiter.limit(lambda: get_settings().praxis_ratelimit_run_create)
async def create_run(
    request: Request,
    body: CreateRunRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> CreateRunResponse:
    run = RunService(db).create_run(user.id, body.goal_text)

    engine = request.app.state.engine
    task = asyncio.create_task(engine.run_pipeline(run.id, user.id, body.goal_text))
    request.app.state.background_tasks.add(task)
    task.add_done_callback(request.app.state.background_tasks.discard)

    return CreateRunResponse(run_id=run.id, status=run.status, stage=run.stage, created_at=run.created_at)


@router.get("", response_model=list[RunSummary])
async def list_runs(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    runs = RunService(db).list_runs(user.id)
    return [
        RunSummary(run_id=r.id, goal_text=r.goal_text, stage=r.stage, status=r.status, created_at=r.created_at)
        for r in runs
    ]


@router.get("/{run_id}", response_model=RunDetailResponse)
async def get_run(run_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> RunDetailResponse:
    detail = RunService(db).get_run_detail(user.id, run_id)
    return RunDetailResponse(**detail)


@router.get("/{run_id}/stream")
async def stream_run(
    run_id: str,
    request: Request,
    from_seq: int = 0,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    # Ownership check before opening the stream.
    RunService(db).get_run_detail(user.id, run_id)
    run_repo = RunRepository(db)
    event_bus = request.app.state.event_bus

    async def event_generator():
        for ev in run_repo.events_since(run_id, from_seq):
            yield _sse_frame(ev.type, ev.payload)

        queue = event_bus.subscribe(run_id)
        try:
            while True:
                if await request.is_disconnected():
                    break
                try:
                    item = await asyncio.wait_for(queue.get(), timeout=15)
                except asyncio.TimeoutError:
                    yield _sse_frame("heartbeat", {})
                    continue
                yield _sse_frame(item["type"], item["payload"])
                if item["type"] in ("run.completed", "run.failed"):
                    break
        finally:
            event_bus.unsubscribe(run_id, queue)

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.post("/{run_id}/cancel", response_model=CancelResponse)
async def cancel_run(run_id: str, request: Request, user: User = Depends(get_current_user)) -> CancelResponse:
    request.app.state.engine.cancel(run_id, user.id)
    return CancelResponse(status="closed")


@router.post("/{run_id}/decisions", response_model=RecordDecisionsResponse)
async def record_decisions(
    run_id: str, body: RecordDecisionsRequest, request: Request, user: User = Depends(get_current_user)
) -> RecordDecisionsResponse:
    engine = request.app.state.engine
    result = engine.record_decisions(run_id, user.id, [d.model_dump() for d in body.decisions])

    if result["run_status"] == "closed":
        # Nothing was approved, so execute_approved (where LEARN normally
        # runs) will never be called for this run — give the reject pattern
        # a chance here instead (docs/04 LEARN).
        task = asyncio.create_task(engine.learn_from_closed_run(run_id, user.id))
        request.app.state.background_tasks.add(task)
        task.add_done_callback(request.app.state.background_tasks.discard)

    return RecordDecisionsResponse(**result)


@router.post("/{run_id}/execute", response_model=ExecuteResponse, status_code=202)
async def execute_run(
    run_id: str, body: ExecuteRequest, request: Request, user: User = Depends(get_current_user)
) -> ExecuteResponse:
    engine = request.app.state.engine
    task = asyncio.create_task(engine.execute_approved(run_id, user.id, body.action_ids))
    request.app.state.background_tasks.add(task)
    task.add_done_callback(request.app.state.background_tasks.discard)

    queued = len(body.action_ids) if body.action_ids else -1
    return ExecuteResponse(run_id=run_id, status="executing", queued=queued)


@router.post("/{run_id}/actions/{action_id}/undo", response_model=UndoResponse)
async def undo_action(
    run_id: str, action_id: str, request: Request, user: User = Depends(get_current_user)
) -> UndoResponse:
    request.app.state.engine.undo(run_id, user.id, action_id)
    return UndoResponse(action_id=action_id, status="undone", undone_at=datetime.now(timezone.utc).isoformat())
