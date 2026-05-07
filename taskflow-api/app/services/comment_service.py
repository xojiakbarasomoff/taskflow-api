"""Comment service."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.comment import Comment
from app.models.user import User
from app.schemas.comment import CommentCreate


class CommentService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_for_task(self, task_id: int) -> list[Comment]:
        stmt = (
            select(Comment)
            .options(selectinload(Comment.author))
            .where(Comment.task_id == task_id)
            .order_by(Comment.created_at)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def create(self, task_id: int, payload: CommentCreate, author: User) -> Comment:
        comment = Comment(
            task_id=task_id,
            author_id=author.id,
            body=payload.body,
        )
        self.db.add(comment)
        await self.db.commit()

        # Reload with the author relationship eagerly populated.
        stmt = select(Comment).options(selectinload(Comment.author)).where(Comment.id == comment.id)
        return (await self.db.execute(stmt)).scalar_one()
