from collections.abc import Iterator
from typing import Any, Self

import pytest
from fastapi.testclient import TestClient

from app.core.auth import AuthenticatedUser, get_current_user
from app.core.config import Settings, get_settings
from app.main import app

client = TestClient(app)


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
def workspace_client(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    app.dependency_overrides[get_current_user] = lambda: AuthenticatedUser(
        id="user-123", email="owner@example.com"
    )
    app.dependency_overrides[get_settings] = lambda: Settings(
        supabase_url="https://example.supabase.co",
        supabase_anon_key="public-anon-key",
    )
    monkeypatch.setattr("app.api.workspaces.httpx.AsyncClient", FakeAsyncClient)
    FakeAsyncClient.expected_headers = {
        "apikey": "public-anon-key",
        "Authorization": "Bearer test-access-token",
        "Content-Type": "application/json",
    }
    yield
    app.dependency_overrides.clear()


def test_list_workspaces_returns_only_rpc_rows(workspace_client: None) -> None:
    FakeAsyncClient.expected_url = (
        "https://example.supabase.co/rest/v1/rpc/list_my_workspaces"
    )
    FakeAsyncClient.expected_payload = {}
    FakeAsyncClient.response = FakeResponse(
        200,
        [
            {
                "id": "workspace-1",
                "name": "Northstar Store",
                "slug": "northstar-store",
                "status": "active",
                "timezone": "Asia/Dhaka",
                "locale": "en",
                "role": "owner",
            }
        ],
    )

    response = client.get(
        "/api/v1/workspaces",
        headers={"Authorization": "Bearer test-access-token"},
    )

    assert response.status_code == 200
    assert response.json()[0]["name"] == "Northstar Store"
    assert response.json()[0]["role"] == "owner"


def test_create_workspace_calls_authenticated_rpc(workspace_client: None) -> None:
    FakeAsyncClient.expected_url = (
        "https://example.supabase.co/rest/v1/rpc/create_workspace"
    )
    FakeAsyncClient.expected_payload = {
        "p_name": "Northstar Store",
        "p_slug": "northstar-store",
        "p_timezone": "Asia/Dhaka",
        "p_locale": "en",
    }
    FakeAsyncClient.response = FakeResponse(
        200,
        [
            {
                "id": "workspace-1",
                "name": "Northstar Store",
                "slug": "northstar-store",
                "role": "owner",
            }
        ],
    )

    response = client.post(
        "/api/v1/workspaces",
        headers={"Authorization": "Bearer test-access-token"},
        json={
            "name": " Northstar Store ",
            "slug": "Northstar-Store",
            "timezone": "Asia/Dhaka",
            "locale": "en",
        },
    )

    assert response.status_code == 201
    assert response.json()["role"] == "owner"
    assert response.json()["slug"] == "northstar-store"


def test_create_workspace_rejects_invalid_slug(workspace_client: None) -> None:
    response = client.post(
        "/api/v1/workspaces",
        headers={"Authorization": "Bearer test-access-token"},
        json={"name": "Northstar Store", "slug": "not a slug"},
    )

    assert response.status_code == 422


def test_workspace_rpc_conflict_is_reported(workspace_client: None) -> None:
    FakeAsyncClient.expected_url = (
        "https://example.supabase.co/rest/v1/rpc/create_workspace"
    )
    FakeAsyncClient.expected_payload = {
        "p_name": "Northstar Store",
        "p_slug": "northstar-store",
        "p_timezone": "UTC",
        "p_locale": "en",
    }
    FakeAsyncClient.response = FakeResponse(409, {"code": "23505"})

    response = client.post(
        "/api/v1/workspaces",
        headers={"Authorization": "Bearer test-access-token"},
        json={"name": "Northstar Store", "slug": "northstar-store"},
    )

    assert response.status_code == 409
