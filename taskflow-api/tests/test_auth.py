"""Tests for authentication endpoints."""

import pytest
from httpx import AsyncClient


class TestRegister:
    async def test_register_success(self, client: AsyncClient) -> None:
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "newuser@example.com",
                "password": "SecurePass123",
                "full_name": "New User",
            },
        )
        assert response.status_code == 201
        body = response.json()
        assert body["email"] == "newuser@example.com"
        assert body["full_name"] == "New User"
        assert "id" in body
        assert "password" not in body
        assert "hashed_password" not in body

    async def test_register_duplicate_email(
        self,
        client: AsyncClient,
        registered_user: dict[str, str],
    ) -> None:
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": registered_user["email"],
                "password": "AnotherPass123",
                "full_name": "Duplicate",
            },
        )
        assert response.status_code == 409

    async def test_register_invalid_email(self, client: AsyncClient) -> None:
        response = await client.post(
            "/api/v1/auth/register",
            json={"email": "not-an-email", "password": "SecurePass123", "full_name": "X"},
        )
        assert response.status_code == 422

    async def test_register_short_password(self, client: AsyncClient) -> None:
        response = await client.post(
            "/api/v1/auth/register",
            json={"email": "x@example.com", "password": "short", "full_name": "X"},
        )
        assert response.status_code == 422


class TestLogin:
    async def test_login_success(
        self,
        client: AsyncClient,
        registered_user: dict[str, str],
    ) -> None:
        response = await client.post(
            "/api/v1/auth/login",
            json={
                "email": registered_user["email"],
                "password": registered_user["password"],
            },
        )
        assert response.status_code == 200
        body = response.json()
        assert "access_token" in body
        assert "refresh_token" in body
        assert body["token_type"] == "bearer"

    async def test_login_wrong_password(
        self,
        client: AsyncClient,
        registered_user: dict[str, str],
    ) -> None:
        response = await client.post(
            "/api/v1/auth/login",
            json={"email": registered_user["email"], "password": "WrongPassword123"},
        )
        assert response.status_code == 401

    async def test_login_unknown_email(self, client: AsyncClient) -> None:
        response = await client.post(
            "/api/v1/auth/login",
            json={"email": "ghost@example.com", "password": "DoesNotMatter1"},
        )
        assert response.status_code == 401


class TestRefresh:
    async def test_refresh_returns_new_tokens(
        self,
        client: AsyncClient,
        registered_user: dict[str, str],
    ) -> None:
        login = await client.post(
            "/api/v1/auth/login",
            json={
                "email": registered_user["email"],
                "password": registered_user["password"],
            },
        )
        refresh_token = login.json()["refresh_token"]

        response = await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": refresh_token},
        )
        assert response.status_code == 200
        assert "access_token" in response.json()

    async def test_refresh_with_access_token_fails(
        self,
        client: AsyncClient,
        registered_user: dict[str, str],
    ) -> None:
        """Access tokens must not be accepted at the refresh endpoint."""
        login = await client.post(
            "/api/v1/auth/login",
            json={
                "email": registered_user["email"],
                "password": registered_user["password"],
            },
        )
        access_token = login.json()["access_token"]

        response = await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": access_token},
        )
        assert response.status_code == 401

    async def test_refresh_with_garbage(self, client: AsyncClient) -> None:
        response = await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": "totally-not-a-jwt"},
        )
        assert response.status_code == 401


class TestMe:
    async def test_me_authenticated(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
    ) -> None:
        response = await client.get("/api/v1/auth/me", headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["email"] == "alice@example.com"

    async def test_me_unauthenticated(self, client: AsyncClient) -> None:
        response = await client.get("/api/v1/auth/me")
        assert response.status_code == 401

    @pytest.mark.parametrize(
        "header",
        ["Bearer not.a.jwt", "BadScheme abc", "Bearer "],
    )
    async def test_me_invalid_token(self, client: AsyncClient, header: str) -> None:
        response = await client.get("/api/v1/auth/me", headers={"Authorization": header})
        assert response.status_code == 401
