"""API route modules."""

from fastapi import APIRouter

from app.api.routes import students

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(students.router, prefix="/students", tags=["students"])
