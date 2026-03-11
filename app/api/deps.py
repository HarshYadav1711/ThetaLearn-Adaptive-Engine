"""FastAPI dependency injection."""

from app.services.question import QuestionService
from app.services.student import StudentService
from app.services.user_session import UserSessionService


def get_student_service() -> StudentService:
    """Return a StudentService instance (stateless, can be created per request)."""
    return StudentService()


def get_question_service() -> QuestionService:
    """Return a QuestionService instance."""
    return QuestionService()


def get_user_session_service() -> UserSessionService:
    """Return a UserSessionService instance."""
    return UserSessionService()
