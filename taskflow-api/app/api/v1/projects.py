"""Projects router: CRUD plus listing accessible projects."""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import CurrentUser, DbSession
from app.core.pagination import Page, PaginationParams, build_page, paginate
from app.schemas.project import ProjectCreate, ProjectRead, ProjectUpdate
from app.services.project_service import ProjectService

router = APIRouter()


@router.get(
    "",
    response_model=Page[ProjectRead],
    summary="List projects accessible to the current user",
)
async def list_projects(
    current_user: CurrentUser,
    db: DbSession,
    pagination: Annotated[PaginationParams, Depends()],
) -> Page[ProjectRead]:
    service = ProjectService(db)
    stmt = service.list_for_user_query(current_user)
    items, total = await paginate(db, stmt, pagination)
    return build_page(
        [ProjectRead.model_validate(p) for p in items],
        total,
        pagination,
    )


@router.post(
    "",
    response_model=ProjectRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new project",
)
async def create_project(
    payload: ProjectCreate,
    current_user: CurrentUser,
    db: DbSession,
) -> ProjectRead:
    project = await ProjectService(db).create(payload, owner=current_user)
    return ProjectRead.model_validate(project)


@router.get(
    "/{project_id}",
    response_model=ProjectRead,
    summary="Get a project by id",
)
async def get_project(
    project_id: int,
    current_user: CurrentUser,
    db: DbSession,
) -> ProjectRead:
    project = await ProjectService(db).get_for_user(project_id, current_user)
    return ProjectRead.model_validate(project)


@router.patch(
    "/{project_id}",
    response_model=ProjectRead,
    summary="Update a project (owner only)",
)
async def update_project(
    project_id: int,
    payload: ProjectUpdate,
    current_user: CurrentUser,
    db: DbSession,
) -> ProjectRead:
    service = ProjectService(db)
    project = await service.get_for_user(project_id, current_user)
    await service.assert_owner(project, current_user)
    updated = await service.update(project, payload)
    return ProjectRead.model_validate(updated)


@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a project (owner only)",
)
async def delete_project(
    project_id: int,
    current_user: CurrentUser,
    db: DbSession,
) -> None:
    service = ProjectService(db)
    project = await service.get_for_user(project_id, current_user)
    await service.assert_owner(project, current_user)
    await service.delete(project)
