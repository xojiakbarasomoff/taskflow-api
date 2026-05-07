"""Task Pydantic schemas."""

from datetime import datetime

from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from app.models.task import TaskPriority, TaskStatus


class TaskBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=5000)
    status: TaskStatus = TaskStatus.TODO
    priority: TaskPriority = TaskPriority.MEDIUM
    due_date: datetime | None = None
    assignee_id: int | None = None


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=5000)
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    due_date: datetime | None = None
    assignee_id: int | None = None


class TaskRead(TaskBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    creator_id: int
    created_at: datetime
    updated_at: datetime


class TaskFilter:
    """Query-string filter for `GET /projects/{id}/tasks`.

    Used as a FastAPI dependency, so all fields appear as query parameters.
    """

    def __init__(
        self,
        status: TaskStatus | None = Query(default=None),
        priority: TaskPriority | None = Query(default=None),
        assignee_id: int | None = Query(default=None),
        search: str | None = Query(
            default=None,
            min_length=1,
            max_length=100,
            description="Case-insensitive substring search over title.",
        ),
    ) -> None:
        self.status = status
        self.priority = priority
        self.assignee_id = assignee_id
        self.search = search
