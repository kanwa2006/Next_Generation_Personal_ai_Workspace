from __future__ import annotations

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=10, max_length=200)
    display_name: str = Field(min_length=1, max_length=100)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=200)


class UserResponse(BaseModel):
    id: str
    email: str
    display_name: str


class WorkspaceInfo(BaseModel):
    connector: str
    label: str


class MeResponse(UserResponse):
    workspace: WorkspaceInfo


class AuthResponse(BaseModel):
    user: UserResponse
    access_token: str
    expires_in: int
