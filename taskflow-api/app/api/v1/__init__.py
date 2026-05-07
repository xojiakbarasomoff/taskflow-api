"""Aggregates all v1 sub-routers."""

from fastapi import APIRouter

from app.api.v1 import auth, projects, tasks, users

router = APIRouter()
router.include_router(auth.router, prefix="/auth", tags=["auth"])
router.include_router(users.router, prefix="/users", tags=["users"])
router.include_router(projects.router, prefix="/projects", tags=["projects"])
router.include_router(tasks.router, tags=["tasks"])
