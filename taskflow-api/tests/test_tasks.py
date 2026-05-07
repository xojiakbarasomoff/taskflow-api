"""Tests for task and comment endpoints."""

import pytest_asyncio
from httpx import AsyncClient


@pytest_asyncio.fixture
async def project_id(client: AsyncClient, auth_headers: dict[str, str]) -> int:
    """Create a project for the authenticated user."""
    response = await client.post(
        "/api/v1/projects",
        headers=auth_headers,
        json={"name": "Test Project"},
    )
    return int(response.json()["id"])


class TestCreateTask:
    async def test_create_minimal(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
        project_id: int,
    ) -> None:
        response = await client.post(
            f"/api/v1/projects/{project_id}/tasks",
            headers=auth_headers,
            json={"title": "Write tests"},
        )
        assert response.status_code == 201
        body = response.json()
        assert body["title"] == "Write tests"
        assert body["status"] == "todo"
        assert body["priority"] == "medium"

    async def test_create_full(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
        project_id: int,
    ) -> None:
        response = await client.post(
            f"/api/v1/projects/{project_id}/tasks",
            headers=auth_headers,
            json={
                "title": "Deploy to staging",
                "description": "Push the latest build",
                "status": "in_progress",
                "priority": "high",
            },
        )
        assert response.status_code == 201
        body = response.json()
        assert body["status"] == "in_progress"
        assert body["priority"] == "high"

    async def test_invalid_status_rejected(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
        project_id: int,
    ) -> None:
        response = await client.post(
            f"/api/v1/projects/{project_id}/tasks",
            headers=auth_headers,
            json={"title": "x", "status": "not_a_status"},
        )
        assert response.status_code == 422


class TestListTasks:
    async def test_filter_by_status(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
        project_id: int,
    ) -> None:
        # Create three tasks with different statuses.
        for status in ("todo", "in_progress", "done"):
            await client.post(
                f"/api/v1/projects/{project_id}/tasks",
                headers=auth_headers,
                json={"title": f"Task {status}", "status": status},
            )

        response = await client.get(
            f"/api/v1/projects/{project_id}/tasks?status=done",
            headers=auth_headers,
        )
        body = response.json()
        assert body["total"] == 1
        assert body["items"][0]["status"] == "done"

    async def test_search_by_title(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
        project_id: int,
    ) -> None:
        for title in ("Buy milk", "Write report", "Buy eggs"):
            await client.post(
                f"/api/v1/projects/{project_id}/tasks",
                headers=auth_headers,
                json={"title": title},
            )

        response = await client.get(
            f"/api/v1/projects/{project_id}/tasks?search=buy",
            headers=auth_headers,
        )
        body = response.json()
        assert body["total"] == 2


class TestUpdateTask:
    async def test_partial_update(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
        project_id: int,
    ) -> None:
        create = await client.post(
            f"/api/v1/projects/{project_id}/tasks",
            headers=auth_headers,
            json={"title": "Original", "priority": "low"},
        )
        task_id = create.json()["id"]

        response = await client.patch(
            f"/api/v1/tasks/{task_id}",
            headers=auth_headers,
            json={"status": "done"},
        )
        body = response.json()
        # Status updated, but title and priority preserved.
        assert body["status"] == "done"
        assert body["title"] == "Original"
        assert body["priority"] == "low"


class TestComments:
    async def test_create_and_list_comments(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
        project_id: int,
    ) -> None:
        create_task = await client.post(
            f"/api/v1/projects/{project_id}/tasks",
            headers=auth_headers,
            json={"title": "Discuss"},
        )
        task_id = create_task.json()["id"]

        comment = await client.post(
            f"/api/v1/tasks/{task_id}/comments",
            headers=auth_headers,
            json={"body": "Looks good!"},
        )
        assert comment.status_code == 201
        assert comment.json()["body"] == "Looks good!"
        assert comment.json()["author"]["email"] == "alice@example.com"

        list_response = await client.get(
            f"/api/v1/tasks/{task_id}/comments",
            headers=auth_headers,
        )
        assert list_response.status_code == 200
        assert len(list_response.json()) == 1
