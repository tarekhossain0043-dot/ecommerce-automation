from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.auth import AuthenticatedUser, get_current_user
from app.core.config import Settings, get_settings
from app.core.supabase import call_supabase_rpc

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


@router.get("", response_model=list[WorkspaceSummary])
async def list_workspaces(
    request: Request,
    _current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> list[WorkspaceSummary]:
    rows = await call_supabase_rpc("list_my_workspaces", {}, request, settings)
    return [WorkspaceSummary.model_validate(row) for row in rows]


@router.post("", response_model=WorkspaceSummary, status_code=status.HTTP_201_CREATED)
async def create_workspace(
    workspace: WorkspaceCreate,
    request: Request,
    _current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> WorkspaceSummary:
    rows = await call_supabase_rpc(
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
