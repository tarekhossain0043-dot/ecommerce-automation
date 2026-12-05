from typing import Annotated, Literal

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.auth import AuthenticatedUser, get_current_user
from app.core.config import Settings, get_settings

router = APIRouter(prefix="/api/v1/workspaces", tags=["workspaces"])


class WorkspaceCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    slug: str = Field(min_length=2, max_length=80, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    timezone: str = Field(default="UTC", min_length=1, max_length=64)
    locale: str = Field(default="en", min_length=2, max_length=16)

    @field_validator("name")
    @classmethod
    def trim_name(cls, value: str) -> str:
        normalized = value.strip()
        if len(normalized) < 2:
            raise ValueError("Workspace name must contain at least 2 characters.")
        return normalized

    @field_validator("slug", mode="before")
    @classmethod
    def normalize_slug(cls, value: str) -> str:
        return value.strip().lower()


class WorkspaceSummary(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: str
    name: str
    slug: str
    status: str = "active"
    timezone: str = "UTC"
    locale: str = "en"
    role: Literal["owner", "admin", "agent", "analyst"]


async def call_workspace_rpc(
    function_name: str,
    payload: dict[str, str],
    request: Request,
    settings: Settings,
) -> list[dict[str, str]]:
    if not settings.supabase_url or not settings.supabase_anon_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Workspace storage is not configured.",
        )

    authorization = request.headers.get("authorization")
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="A valid bearer access token is required.",
        )

    endpoint = f"{settings.supabase_url.rstrip('/')}/rest/v1/rpc/{function_name}"
    headers = {
        "apikey": settings.supabase_anon_key,
        "Authorization": authorization,
        "Content-Type": "application/json",
    }

    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            response = await client.post(endpoint, json=payload, headers=headers)
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Workspace storage is temporarily unavailable.",
        ) from exc

    if response.status_code in (401, 403):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Workspace request was not authorized.",
        )
    if response.status_code == 409:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A workspace with this slug already exists.",
        )
    if response.status_code == 429 or response.status_code >= 500:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Workspace storage is temporarily unavailable.",
        )
    if response.status_code >= 400:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Workspace details were rejected.",
        )

    try:
        data = response.json()
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Workspace storage returned an invalid response.",
        ) from exc

    if not isinstance(data, list):
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Workspace storage returned an invalid response.",
        )
    return data


@router.get("", response_model=list[WorkspaceSummary])
async def list_workspaces(
    request: Request,
    _current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> list[WorkspaceSummary]:
    rows = await call_workspace_rpc("list_my_workspaces", {}, request, settings)
    return [WorkspaceSummary.model_validate(row) for row in rows]


@router.post("", response_model=WorkspaceSummary, status_code=status.HTTP_201_CREATED)
async def create_workspace(
    workspace: WorkspaceCreate,
    request: Request,
    _current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> WorkspaceSummary:
    rows = await call_workspace_rpc(
        "create_workspace",
        {
            "p_name": workspace.name,
            "p_slug": workspace.slug,
            "p_timezone": workspace.timezone,
            "p_locale": workspace.locale,
        },
        request,
        settings,
    )
    if len(rows) != 1:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Workspace storage did not confirm workspace creation.",
        )
    return WorkspaceSummary.model_validate(rows[0])
