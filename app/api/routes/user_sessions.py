"""User session endpoints. All access via UserSessionService."""

from fastapi import APIRouter, Depends

from app.api.deps import get_user_session_service
from app.models.schemas import UserSession, UserSessionCreate, UserSessionUpdate
from app.services.user_session import UserSessionService

router = APIRouter()


@router.post("", response_model=UserSession, status_code=201)
def create_session(
    payload: UserSessionCreate,
    service: UserSessionService = Depends(get_user_session_service),
) -> UserSession:
    """Create a new user session for adaptive testing."""
    return service.create(payload)


@router.get("/{session_id}", response_model=UserSession)
def get_session(
    session_id: str,
    service: UserSessionService = Depends(get_user_session_service),
) -> UserSession:
    """Get a session by its MongoDB document id."""
    return service.get_by_id(session_id)


@router.patch("/{session_id}", response_model=UserSession)
def update_session(
    session_id: str,
    payload: UserSessionUpdate,
    service: UserSessionService = Depends(get_user_session_service),
) -> UserSession:
    """Partially update session state (ability_score, questions_answered, current_question, completed)."""
    return service.update(session_id, payload)
