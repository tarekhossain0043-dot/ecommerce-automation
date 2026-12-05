from collections.abc import Iterator
from typing import Any, Self

import pytest
from fastapi.testclient import TestClient

from app.core.auth import AuthenticatedUser, get_current_user
from app.core.config import Settings, get_settings
from app.main import app

client = TestClient(app)
WORKSPACE_ID = "123e4567-e89b-12d3-a456-426614174000"


class FakeResponse:
    def __init__(self, status_code: int, payload: Any) -> None:
        self.status_code = status_code
        self.payload = payload

    def json(self) -> Any:
        return self.payload


class FakeAsyncClient:
    response: FakeResponse
    expected_url: str
    expected_payload: dict[str, str]
    expected_headers: dict[str, str]

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        pass

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(self, *args: object) -> None:
        return None

    async def post(
        self, url: str, json: dict[str, str], headers: dict[str, str]
    ) -> FakeResponse:
        assert url == self.expected_url
        assert json == self.expected_payload
        assert headers == self.expected_headers
        return self.response


@pytest.fixture
def auth_client(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    app.dependency_overrides[get_current_user] = lambda: AuthenticatedUser(
        id="user-123", email="member@example.com"
    )
    app.dependency_overrides[get_settings] = lambda: Settings(
        supabase_url="https://example.supabase.co",
        supabase_anon_key="public-anon-key",
    )
    monkeypatch.setattr("app.core.supabase.httpx.AsyncClient", FakeAsyncClient)
    FakeAsyncClient.expected_url = (
        "https://example.supabase.co/rest/v1/rpc/get_workspace_access"
    )
    FakeAsyncClient.expected_headers = {
        "apikey": "public-anon-key",
        "Authorization": "Bearer test-access-token",
        "Content-Type": "application/json",
    }
    yield
    app.dependency_overrides.clear()


def test_workspace_context_requires_workspace_header(auth_client: None) -> None:
    response = client.get(
        "/api/v1/workspaces/current",
        headers={"Authorization": "Bearer test-access-token"},
    )
    assert response.status_code == 400


def test_workspace_context_rejects_malformed_workspace_id(auth_client: None) -> None:
    response = client.get(
        "/api/v1/workspaces/current",
        headers={
            "Authorization": "Bearer test-access-token",
            "X-Workspace-ID": "not-a-uuid",
        },
    )
    assert response.status_code == 400


def test_workspace_context_denies_non_members(auth_client: None) -> None:
    FakeAsyncClient.expected_payload = {"p_workspace_id": WORKSPACE_ID}
    FakeAsyncClient.response = FakeResponse(200, [])

    response = client.get(
        "/api/v1/workspaces/current",
        headers={
            "Authorization": "Bearer test-access-token",
            "X-Workspace-ID": WORKSPACE_ID,
        },
    )

    assert response.status_code == 403


def test_agent_can_read_own_workspace_context(auth_client: None) -> None:
    FakeAsyncClient.expected_payload = {"p_workspace_id": WORKSPACE_ID}
    FakeAsyncClient.response = FakeResponse(
        200,
        [{"id": WORKSPACE_ID, "name": "Store", "slug": "store", "role": "agent"}],
    )

    response = client.get(
        "/api/v1/workspaces/current",
        headers={
            "Authorization": "Bearer test-access-token",
            "X-Workspace-ID": WORKSPACE_ID,
        },
    )

    assert response.status_code == 200
    assert response.json()["role"] == "agent"


def test_agent_cannot_read_workspace_member_directory(auth_client: None) -> None:
    FakeAsyncClient.expected_payload = {"p_workspace_id": WORKSPACE_ID}
    FakeAsyncClient.response = FakeResponse(
        200,
        [{"id": WORKSPACE_ID, "name": "Store", "slug": "store", "role": "agent"}],
    )

    response = client.get(
        "/api/v1/workspaces/current/members",
        headers={
            "Authorization": "Bearer test-access-token",
            "X-Workspace-ID": WORKSPACE_ID,
        },
    )

    assert response.status_code == 403


def test_owner_can_read_workspace_member_directory(
    auth_client: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    FakeAsyncClient.expected_payload = {"p_workspace_id": WORKSPACE_ID}
    FakeAsyncClient.response = FakeResponse(
        200,
        [{"id": WORKSPACE_ID, "name": "Store", "slug": "store", "role": "owner"}],
    )

    async def post_members(
        self: FakeAsyncClient, url: str, json: dict[str, str], headers: dict[str, str]
    ) -> FakeResponse:
        if url.endswith("/get_workspace_access"):
            assert json == {"p_workspace_id": WORKSPACE_ID}
            return FakeResponse(
                200,
                [{"id": WORKSPACE_ID, "name": "Store", "slug": "store", "role": "owner"}],
            )
        assert url.endswith("/list_workspace_members")
        assert json == {"p_workspace_id": WORKSPACE_ID}
        return FakeResponse(
            200,
            [
                {
                    "user_id": "member-1",
                    "email": "agent@example.com",
                    "full_name": "Store Agent",
                    "role": "agent",
                    "status": "active",
                    "joined_at": "2026-12-05T00:00:00Z",
                }
            ],
        )

    monkeypatch.setattr(FakeAsyncClient, "post", post_members)

    response = client.get(
        "/api/v1/workspaces/current/members",
        headers={
            "Authorization": "Bearer test-access-token",
            "X-Workspace-ID": WORKSPACE_ID,
        },
    )

    assert response.status_code == 200
    assert response.json()[0]["role"] == "agent"
