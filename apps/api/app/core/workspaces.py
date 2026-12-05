from typing import Annotated, Literal
from uuid import UUID

from fastapi import Depends, HTTPException, Request, status
from pydantic import BaseModel, ConfigDict

from app.core.auth import AuthenticatedUser, get_current_user
from app.core.config import Settings, get_settings
from app.core.supabase import call_supabase_rpc


WorkspaceRole = Literal["owner", "admin", "agent", "analyst"]


class WorkspaceContext(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: str
    name: str
    slug: str
    role: WorkspaceRole


class WorkspaceMember(BaseModel):
    model_config = ConfigDict(extra="ignore")

    user_id: str
    email: str | None = None
    full_name: str | None = None
    role: WorkspaceRole
    status: Literal["active", "invited", "suspended"]
    joined_at: str | None = None


async def get_workspace_context(
    request: Request,
    _current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> WorkspaceContext:
    raw_workspace_id = request.headers.get("x-workspace-id")
    if not raw_workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="X-Workspace-ID header is required for this operation.",
        )

    try:
        workspace_id = str(UUID(raw_workspace_id))
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="X-Workspace-ID must be a valid UUID.",
        ) from exc

    rows = await call_supabase_rpc(
        "get_workspace_access",
        {"p_workspace_id": workspace_id},
        request,
        settings,
    )
    if len(rows) != 1:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not an active member of this workspace.",
        )
    return WorkspaceContext.model_validate(rows[0])


def require_workspace_roles(*allowed_roles: WorkspaceRole):
    if not allowed_roles:
        raise ValueError("At least one workspace role must be allowed.")

    async def role_guard(
        workspace: Annotated[WorkspaceContext, Depends(get_workspace_context)],
    ) -> WorkspaceContext:
        if workspace.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your workspace role cannot perform this operation.",
            )
        return workspace

    return role_guard
