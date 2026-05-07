"""Tasks router: nested under projects, plus task-level comments."""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import CurrentUser, DbSession
from app.core.pagination import Page, PaginationParams, build_page, paginate
from app.schemas.comment import CommentCreate, CommentRead
from app.schemas.task import TaskCreate, TaskFilter, TaskRead, TaskUpdate
from app.services.comment_service import CommentService
from app.services.project_service import ProjectService
from app.services.task_service import TaskService

router = APIRouter()


@router.get(
    "/projects/{project_id}/tasks",
    response_model=Page[TaskRead],
    summary="List tasks in a project (filterable, paginated)",
)
async def list_tasks(
    project_id: int,
    current_user: CurrentUser,
    db: DbSession,
    pagination: Annotated[PaginationParams, Depends()],
    filters: Annotated[TaskFilter, Depends()],
) -> Page[TaskRead]:
    # Authorization: user must be a member of the project.
    await ProjectService(db).get_for_user(project_id, current_user)

    stmt = TaskService(db).list_query(project_id, filters)
    items, total = await paginate(db, stmt, pagination)
    return build_page(
        [TaskRead.model_validate(t) for t in items],
        total,
        pagination,
    )


@router.post(
    "/projects/{project_id}/tasks",
    response_model=TaskRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a task in a project",
)
async def create_task(
    project_id: int,
    payload: TaskCreate,
    current_user: CurrentUser,
    db: DbSession,
) -> TaskRead:
    await ProjectService(db).get_for_user(project_id, current_user)
    task = await TaskService(db).create(project_id, payload, current_user)
    return TaskRead.model_validate(task)


@router.get(
    "/tasks/{task_id}",
    response_model=TaskRead,
    summary="Get a task by id",
)
async def get_task(
    task_id: int,
    current_user: CurrentUser,
    db: DbSession,
) -> TaskRead:
    service = TaskService(db)
    task = await service.get(task_id)
    await ProjectService(db).get_for_user(task.project_id, current_user)
    return TaskRead.model_validate(task)


@router.patch(
    "/tasks/{task_id}",
    response_model=TaskRead,
    summary="Update a task",
)
async def update_task(
    task_id: int,
    payload: TaskUpdate,
    current_user: CurrentUser,
    db: DbSession,
) -> TaskRead:
    service = TaskService(db)
    task = await service.get(task_id)
    await ProjectService(db).get_for_user(task.project_id, current_user)
    updated = await service.update(task, payload)
    return TaskRead.model_validate(updated)


@router.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a task",
)
async def delete_task(
    task_id: int,
    current_user: CurrentUser,
    db: DbSession,
) -> None:
    service = TaskService(db)
    task = await service.get(task_id)
    await ProjectService(db).get_for_user(task.project_id, current_user)
    await service.delete(task)


# ---------------------------------------------------------------------------
# Comments (nested under tasks)
# ---------------------------------------------------------------------------


@router.get(
    "/tasks/{task_id}/comments",
    response_model=list[CommentRead],
    summary="List comments on a task",
)
async def list_comments(
    task_id: int,
    current_user: CurrentUser,
    db: DbSession,
) -> list[CommentRead]:
    task_service = TaskService(db)
    task = await task_service.get(task_id)
    await ProjectService(db).get_for_user(task.project_id, current_user)

    comments = await CommentService(db).list_for_task(task_id)
    return [CommentRead.model_validate(c) for c in comments]


@router.post(
    "/tasks/{task_id}/comments",
    response_model=CommentRead,
    status_code=status.HTTP_201_CREATED,
    summary="Add a comment to a task",
)
async def create_comment(
    task_id: int,
    payload: CommentCreate,
    current_user: CurrentUser,
    db: DbSession,
) -> CommentRead:
    task_service = TaskService(db)
    task = await task_service.get(task_id)
    await ProjectService(db).get_for_user(task.project_id, current_user)

    comment = await CommentService(db).create(task_id, payload, current_user)
    return CommentRead.model_validate(comment)
