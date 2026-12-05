import re
from typing import Any

import httpx
from fastapi import HTTPException, Request, status

from app.core.config import Settings

_RPC_NAME = re.compile(r"^[a-z][a-z0-9_]{0,62}$")


async def call_supabase_rpc(
    function_name: str,
    payload: dict[str, str],
    request: Request,
    settings: Settings,
) -> list[dict[str, Any]]:
    if not _RPC_NAME.fullmatch(function_name):
        raise ValueError("Invalid internal Supabase RPC name.")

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

    if response.status_code == 401:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="The Supabase access token is invalid or expired.",
        )
    if response.status_code == 403:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="The workspace role does not permit this operation.",
        )
    if response.status_code == 409:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The requested workspace operation conflicts with existing data.",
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

    if not isinstance(data, list) or not all(isinstance(row, dict) for row in data):
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Workspace storage returned an invalid response.",
        )
    return data
