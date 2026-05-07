"""Tests for project endpoints."""

from httpx import AsyncClient


class TestCreateProject:
    async def test_create_success(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
    ) -> None:
        response = await client.post(
            "/api/v1/projects",
            headers=auth_headers,
            json={"name": "My Project", "description": "Trying things out"},
        )
        assert response.status_code == 201
        body = response.json()
        assert body["name"] == "My Project"
        assert body["description"] == "Trying things out"
        assert "owner" in body
        assert body["owner"]["email"] == "alice@example.com"

    async def test_create_unauthenticated(self, client: AsyncClient) -> None:
        response = await client.post(
            "/api/v1/projects",
            json={"name": "X"},
        )
        assert response.status_code == 401

    async def test_create_blank_name_rejected(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
    ) -> None:
        response = await client.post(
            "/api/v1/projects",
            headers=auth_headers,
            json={"name": ""},
        )
        assert response.status_code == 422


class TestListProjects:
    async def test_list_empty(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
    ) -> None:
        response = await client.get("/api/v1/projects", headers=auth_headers)
        assert response.status_code == 200
        body = response.json()
        assert body["total"] == 0
        assert body["items"] == []

    async def test_list_includes_owned_project(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
    ) -> None:
        await client.post(
            "/api/v1/projects",
            headers=auth_headers,
            json={"name": "P1"},
        )
        response = await client.get("/api/v1/projects", headers=auth_headers)
        assert response.status_code == 200
        body = response.json()
        assert body["total"] == 1
        assert body["items"][0]["name"] == "P1"

    async def test_pagination_size(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
    ) -> None:
        for i in range(5):
            await client.post(
                "/api/v1/projects",
                headers=auth_headers,
                json={"name": f"P{i}"},
            )
        response = await client.get(
            "/api/v1/projects?page=1&size=2",
            headers=auth_headers,
        )
        body = response.json()
        assert body["total"] == 5
        assert len(body["items"]) == 2
        assert body["pages"] == 3


class TestProjectAccess:
    async def test_other_user_cannot_view(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
    ) -> None:
        # Alice creates a project.
        create = await client.post(
            "/api/v1/projects",
            headers=auth_headers,
            json={"name": "Alice's secret project"},
        )
        project_id = create.json()["id"]

        # Bob registers and tries to view it.
        await client.post(
            "/api/v1/auth/register",
            json={
                "email": "bob@example.com",
                "password": "BobsPass123",
                "full_name": "Bob",
            },
        )
        login = await client.post(
            "/api/v1/auth/login",
            json={"email": "bob@example.com", "password": "BobsPass123"},
        )
        bob_headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

        response = await client.get(
            f"/api/v1/projects/{project_id}",
            headers=bob_headers,
        )
        assert response.status_code == 403

    async def test_get_nonexistent(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
    ) -> None:
        response = await client.get("/api/v1/projects/9999", headers=auth_headers)
        assert response.status_code == 404


class TestUpdateAndDelete:
    async def test_update(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
    ) -> None:
        create = await client.post(
            "/api/v1/projects",
            headers=auth_headers,
            json={"name": "Old"},
        )
        project_id = create.json()["id"]

        response = await client.patch(
            f"/api/v1/projects/{project_id}",
            headers=auth_headers,
            json={"name": "New"},
        )
        assert response.status_code == 200
        assert response.json()["name"] == "New"

    async def test_delete(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
    ) -> None:
        create = await client.post(
            "/api/v1/projects",
            headers=auth_headers,
            json={"name": "Goner"},
        )
        project_id = create.json()["id"]

        response = await client.delete(
            f"/api/v1/projects/{project_id}",
            headers=auth_headers,
        )
        assert response.status_code == 204

        # Confirm it's actually gone.
        check = await client.get(
            f"/api/v1/projects/{project_id}",
            headers=auth_headers,
        )
        assert check.status_code == 404
