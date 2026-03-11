"""FastAPI dependency injection."""

from app.services.student import StudentService


def get_student_service() -> StudentService:
    """Return a StudentService instance (stateless, can be created per request)."""
    return StudentService()
