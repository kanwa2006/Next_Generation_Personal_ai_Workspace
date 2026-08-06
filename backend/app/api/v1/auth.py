from __future__ import annotations

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.deps import get_current_user, get_db
from app.core.errors import AuthError
from app.core.ratelimit import limiter
from app.models.user import User
from app.schemas.auth import AuthResponse, LoginRequest, MeResponse, RegisterRequest, UserResponse, WorkspaceInfo
from app.services.auth_service import AuthService
from app.services.workspace_service import WorkspaceService

router = APIRouter(prefix="/auth", tags=["auth"])

_COOKIE_NAME = "praxis_refresh"
_COOKIE_PATH = "/api/v1/auth"


def _set_refresh_cookie(response: Response, token: str, settings: Settings) -> None:
    response.set_cookie(
        key=_COOKIE_NAME,
        value=token,
        max_age=settings.praxis_refresh_token_days * 86400,
        path=_COOKIE_PATH,
        httponly=True,
        secure=settings.praxis_cookie_secure,
        samesite=settings.praxis_cookie_samesite,  # type: ignore[arg-type]
    )


@router.post("/register", response_model=AuthResponse, status_code=201)
@limiter.limit(lambda: get_settings().praxis_ratelimit_register)
async def register(
    request: Request,
    body: RegisterRequest,
    response: Response,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> AuthResponse:
    service = AuthService(db, settings)
    user, access_token, refresh_token = service.register(
        email=body.email, password=body.password, display_name=body.display_name
    )
    if settings.praxis_seed_on_first_login:
        WorkspaceService(db).seed_if_needed(user)
    _set_refresh_cookie(response, refresh_token, settings)
    return AuthResponse(
        user=UserResponse(id=user.id, email=user.email, display_name=user.display_name),
        access_token=access_token,
        expires_in=settings.praxis_access_token_minutes * 60,
    )


@router.post("/login", response_model=AuthResponse)
@limiter.limit(lambda: get_settings().praxis_ratelimit_login)
async def login(
    request: Request,
    body: LoginRequest,
    response: Response,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> AuthResponse:
    service = AuthService(db, settings)
    user, access_token, refresh_token = service.login(email=body.email, password=body.password)
    if settings.praxis_seed_on_first_login:
        WorkspaceService(db).seed_if_needed(user)
    _set_refresh_cookie(response, refresh_token, settings)
    return AuthResponse(
        user=UserResponse(id=user.id, email=user.email, display_name=user.display_name),
        access_token=access_token,
        expires_in=settings.praxis_access_token_minutes * 60,
    )


@router.post("/refresh", response_model=AuthResponse)
async def refresh(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> AuthResponse:
    raw_token = request.cookies.get(_COOKIE_NAME)
    if not raw_token:
        raise AuthError("Please sign in again.")
    service = AuthService(db, settings)
    user, access_token, new_refresh_token = service.refresh(raw_token)
    _set_refresh_cookie(response, new_refresh_token, settings)
    return AuthResponse(
        user=UserResponse(id=user.id, email=user.email, display_name=user.display_name),
        access_token=access_token,
        expires_in=settings.praxis_access_token_minutes * 60,
    )


@router.post("/logout", status_code=204)
async def logout(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> None:
    raw_token = request.cookies.get(_COOKIE_NAME)
    if raw_token:
        AuthService(db, settings).logout(raw_token)
    response.delete_cookie(_COOKIE_NAME, path=_COOKIE_PATH)


@router.get("/me", response_model=MeResponse)
async def me(
    request: Request,
    settings: Settings = Depends(get_settings),
    user: User = Depends(get_current_user),
) -> MeResponse:
    return MeResponse(
        id=user.id,
        email=user.email,
        display_name=user.display_name,
        workspace=WorkspaceInfo(connector=settings.praxis_connector, label=settings.praxis_workspace_label),
    )
