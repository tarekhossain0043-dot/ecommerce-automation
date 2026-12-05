from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.core.auth import get_current_user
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

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        pass

    async def __aenter__(self) -> "FakeAsyncClient":
        return self

    async def __aexit__(self, *args: Any) -> None:
        return None

    async def get(self, url: str, headers: dict[str, str]) -> FakeResponse:
        assert url == "https://example.supabase.co/auth/v1/user"
        assert headers["apikey"] == "public-anon-key"
        assert headers["Authorization"] == "Bearer test-access-token"
        return self.response


@pytest.fixture
def configured_auth() -> Iterator[None]:
    app.dependency_overrides[get_settings] = lambda: Settings(
        supabase_url="https://example.supabase.co",
        supabase_anon_key="public-anon-key",
    )
    yield
    app.dependency_overrides.clear()


def test_current_user_requires_bearer_token() -> None:
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_current_user_returns_verified_supabase_identity(
    configured_auth: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    FakeAsyncClient.response = FakeResponse(
        200, {"id": "user-123", "email": "customer@example.com"}
    )
    monkeypatch.setattr("app.core.auth.httpx.AsyncClient", FakeAsyncClient)

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer test-access-token"},
    )

    assert response.status_code == 200
    assert response.json() == {"id": "user-123", "email": "customer@example.com"}


def test_current_user_rejects_invalid_supabase_token(
    configured_auth: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    FakeAsyncClient.response = FakeResponse(401, {"message": "invalid token"})
    monkeypatch.setattr("app.core.auth.httpx.AsyncClient", FakeAsyncClient)

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer test-access-token"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "The access token is invalid or expired."


def test_current_user_handles_auth_provider_outage(
    configured_auth: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    FakeAsyncClient.response = FakeResponse(503, {"message": "unavailable"})
    monkeypatch.setattr("app.core.auth.httpx.AsyncClient", FakeAsyncClient)

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer test-access-token"},
    )

    assert response.status_code == 503


def test_current_user_fails_closed_when_auth_is_not_configured() -> None:
    app.dependency_overrides[get_settings] = lambda: Settings()
    try:
        response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer test-access-token"},
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 503
