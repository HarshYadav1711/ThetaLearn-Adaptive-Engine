"""FastAPI dependency injection."""

from app.services.adaptive_session import AdaptiveSessionService
from app.services.analytics_service import AnalyticsService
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


def get_adaptive_session_service() -> AdaptiveSessionService:
    """Return an AdaptiveSessionService instance."""
    return AdaptiveSessionService()


def get_analytics_service() -> AnalyticsService:
    """Return an AnalyticsService instance."""
    return AnalyticsService()
