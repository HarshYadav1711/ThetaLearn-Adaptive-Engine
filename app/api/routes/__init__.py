"""API route modules."""

from fastapi import APIRouter

from app.api.routes import adaptive, analytics, questions, students, user_sessions

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(students.router, prefix="/students", tags=["students"])
api_router.include_router(questions.router, prefix="/questions", tags=["questions"])
api_router.include_router(user_sessions.router, prefix="/sessions", tags=["sessions"])
api_router.include_router(adaptive.router, tags=["adaptive"])
api_router.include_router(analytics.router, tags=["analytics"])
