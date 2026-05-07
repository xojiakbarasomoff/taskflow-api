"""Task service: CRUD plus filtering."""

from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.task import Task
from app.models.user import User
from app.schemas.task import TaskCreate, TaskFilter, TaskUpdate


class TaskService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    def list_query(self, project_id: int, filters: TaskFilter) -> Select[tuple[Task]]:
        """Build the filtered SELECT statement for tasks in a project."""
        stmt = select(Task).where(Task.project_id == project_id)

        if filters.status is not None:
            stmt = stmt.where(Task.status == filters.status)
        if filters.priority is not None:
            stmt = stmt.where(Task.priority == filters.priority)
        if filters.assignee_id is not None:
            stmt = stmt.where(Task.assignee_id == filters.assignee_id)
        if filters.search is not None:
            stmt = stmt.where(Task.title.ilike(f"%{filters.search}%"))

        return stmt.order_by(Task.created_at.desc())

    async def get(self, task_id: int) -> Task:
        task = await self.db.get(Task, task_id)
        if task is None:
            raise NotFoundError(f"Task {task_id} not found")
        return task

    async def create(self, project_id: int, payload: TaskCreate, creator: User) -> Task:
        task = Task(
            project_id=project_id,
            creator_id=creator.id,
            title=payload.title,
            description=payload.description,
            status=payload.status,
            priority=payload.priority,
            due_date=payload.due_date,
            assignee_id=payload.assignee_id,
        )
        self.db.add(task)
        await self.db.commit()
        await self.db.refresh(task)
        return task

    async def update(self, task: Task, payload: TaskUpdate) -> Task:
        update_data = payload.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(task, field, value)
        await self.db.commit()
        await self.db.refresh(task)
        return task

    async def delete(self, task: Task) -> None:
        await self.db.delete(task)
        await self.db.commit()
