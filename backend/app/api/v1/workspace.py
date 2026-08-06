from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.core.errors import NotFoundError
from app.models.user import User
from app.schemas.workspace import SourceItemResponse, WorkspaceSummary
from app.services.workspace_service import WorkspaceService

router = APIRouter(prefix="/workspace", tags=["workspace"])


@router.get("/summary", response_model=WorkspaceSummary)
async def get_summary(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> WorkspaceSummary:
    return WorkspaceService(db).get_summary(user)


@router.get("/items/{item_id}", response_model=SourceItemResponse)
async def get_item(
    item_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> SourceItemResponse:
    item = WorkspaceService(db).get_item(user.id, item_id)
    if item is None:
        raise NotFoundError()
    return SourceItemResponse(
        id=item.id, kind=item.kind, title=item.title, body=item.body,
        participants=item.participants or [], occurred_at=item.occurred_at, thread_key=item.thread_key,
    )
