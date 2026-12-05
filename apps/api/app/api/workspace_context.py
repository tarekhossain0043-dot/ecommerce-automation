from typing import Annotated

from fastapi import APIRouter, Depends, Request

from app.core.config import Settings, get_settings
from app.core.supabase import call_supabase_rpc
from app.core.workspaces import (
    WorkspaceContext,
    WorkspaceMember,
    get_workspace_context,
    require_workspace_roles,
)

router = APIRouter(prefix="/api/v1/workspaces/current", tags=["workspace access"])


@router.get("", response_model=WorkspaceContext)
async def read_current_workspace(
    workspace: Annotated[WorkspaceContext, Depends(get_workspace_context)],
) -> WorkspaceContext:
    return workspace


@router.get("/members", response_model=list[WorkspaceMember])
async def read_workspace_members(
    request: Request,
    workspace: Annotated[
        WorkspaceContext, Depends(require_workspace_roles("owner", "admin"))
    ],
    settings: Annotated[Settings, Depends(get_settings)],
) -> list[WorkspaceMember]:
    rows = await call_supabase_rpc(
        "list_workspace_members",
        {"p_workspace_id": workspace.id},
        request,
        settings,
    )
    return [WorkspaceMember.model_validate(row) for row in rows]
