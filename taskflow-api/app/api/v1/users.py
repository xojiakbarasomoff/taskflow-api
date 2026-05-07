"""User router: profile updates."""

from fastapi import APIRouter

from app.api.deps import CurrentUser, DbSession
from app.schemas.user import UserRead, UserUpdate
from app.services.user_service import UserService

router = APIRouter()


@router.patch("/me", response_model=UserRead, summary="Update your own profile")
async def update_me(
    payload: UserUpdate,
    current_user: CurrentUser,
    db: DbSession,
) -> UserRead:
    updated = await UserService(db).update(current_user, payload)
    return UserRead.model_validate(updated)
