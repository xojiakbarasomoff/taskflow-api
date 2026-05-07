"""Reusable pagination helpers."""

from typing import Generic, TypeVar

from fastapi import Query
from pydantic import BaseModel, Field
from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

T = TypeVar("T")


class PaginationParams:
    """FastAPI dependency for `?page=1&size=20` style pagination."""

    def __init__(
        self,
        page: int = Query(1, ge=1, description="Page number, 1-indexed."),
        size: int = Query(20, ge=1, le=100, description="Items per page (max 100)."),
    ) -> None:
        self.page = page
        self.size = size

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size

    @property
    def limit(self) -> int:
        return self.size


class Page(BaseModel, Generic[T]):
    """Standard paginated response envelope."""

    items: list[T]
    total: int = Field(description="Total number of items across all pages.")
    page: int
    size: int
    pages: int = Field(description="Total number of pages.")


async def paginate(
    db: AsyncSession,
    stmt: Select[tuple[T]],
    params: PaginationParams,
) -> tuple[list[T], int]:
    """Run a paginated query, returning (items, total_count).

    Issues two queries: one for the count (using a subquery to handle
    joins/filters correctly), and one for the items.
    """
    count_stmt = select(func.count()).select_from(stmt.order_by(None).subquery())
    total: int = (await db.execute(count_stmt)).scalar_one()

    items_stmt = stmt.offset(params.offset).limit(params.limit)
    items_result = await db.execute(items_stmt)
    items = list(items_result.scalars().all())

    return items, total


def build_page(items: list[T], total: int, params: PaginationParams) -> Page[T]:
    """Wrap items + total into a Page response."""
    pages = (total + params.size - 1) // params.size if total else 0
    return Page[T](
        items=items,
        total=total,
        page=params.page,
        size=params.size,
        pages=pages,
    )
