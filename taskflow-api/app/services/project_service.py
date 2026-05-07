"""Project service: CRUD plus authorization checks."""

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import NotFoundError, PermissionDeniedError
from app.models.project import MemberRole, Project, ProjectMember
from app.models.user import User
from app.schemas.project import ProjectCreate, ProjectUpdate


class ProjectService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    def list_for_user_query(self, user: User):  # type: ignore[no-untyped-def]
        """Returns the SELECT statement for a user's accessible projects.

        Includes owned projects and ones the user is a member of.
        Returned as a statement so the pagination helper can run it.
        """
        return (
            select(Project)
            .options(selectinload(Project.owner))
            .outerjoin(ProjectMember, ProjectMember.project_id == Project.id)
            .where(
                or_(
                    Project.owner_id == user.id,
                    ProjectMember.user_id == user.id,
                )
            )
            .order_by(Project.created_at.desc())
            .distinct()
        )

    async def get(self, project_id: int) -> Project:
        stmt = (
            select(Project)
            .options(selectinload(Project.owner), selectinload(Project.members))
            .where(Project.id == project_id)
        )
        project = (await self.db.execute(stmt)).scalar_one_or_none()
        if project is None:
            raise NotFoundError(f"Project {project_id} not found")
        return project

    async def get_for_user(self, project_id: int, user: User) -> Project:
        """Get a project, raising PermissionDenied if the user has no access."""
        project = await self.get(project_id)
        await self.assert_member(project, user)
        return project

    async def assert_member(self, project: Project, user: User) -> None:
        if project.owner_id == user.id:
            return
        is_member = any(m.user_id == user.id for m in project.members)
        if not is_member:
            raise PermissionDeniedError("You are not a member of this project")

    async def assert_owner(self, project: Project, user: User) -> None:
        if project.owner_id != user.id:
            raise PermissionDeniedError("Only the project owner can perform this action")

    async def create(self, payload: ProjectCreate, owner: User) -> Project:
        project = Project(
            name=payload.name,
            description=payload.description,
            owner_id=owner.id,
        )
        self.db.add(project)
        await self.db.flush()  # populate project.id

        # The owner is implicitly a member.
        member = ProjectMember(
            project_id=project.id,
            user_id=owner.id,
            role=MemberRole.OWNER,
        )
        self.db.add(member)
        await self.db.commit()
        return await self.get(project.id)

    async def update(self, project: Project, payload: ProjectUpdate) -> Project:
        if payload.name is not None:
            project.name = payload.name
        if payload.description is not None:
            project.description = payload.description
        await self.db.commit()
        await self.db.refresh(project)
        return project

    async def delete(self, project: Project) -> None:
        await self.db.delete(project)
        await self.db.commit()
