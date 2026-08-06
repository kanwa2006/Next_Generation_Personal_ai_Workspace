from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from app.core.config import Settings, get_settings
from app.core.deps import get_current_user, get_provider_manager
from app.providers.manager import ProviderManager

router = APIRouter(prefix="/system", tags=["system"])


@router.get("/health")
async def health(request: Request) -> dict:
    provider_manager: ProviderManager = request.app.state.provider_manager
    provider_status = "ok" if provider_manager.is_available() else "degraded"
    return {
        "status": "ok",
        "version": "0.1.0",
        "database": "ok",
        "provider": provider_status,
    }


@router.get("/providers")
async def providers(
    request: Request,
    settings: Settings = Depends(get_settings),
    _user=Depends(get_current_user),
    provider_manager: ProviderManager = Depends(get_provider_manager),
):
    # Never enabled in a deployed configuration (docs/03 §10).
    if not settings.praxis_debug:
        return JSONResponse(status_code=404, content={"error": {"code": "NOT_FOUND", "message": "Not found."}})
    return provider_manager.health()
