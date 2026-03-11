"""Adaptive testing engine endpoints."""

from fastapi import APIRouter, Depends

from app.api.deps import get_adaptive_session_service
from app.models.schemas import (
    NextQuestionResponse,
    StartSessionRequest,
    StartSessionResponse,
    SubmitAnswerRequest,
    SubmitAnswerResponse,
)
from app.services.adaptive_session import AdaptiveSessionService

router = APIRouter()


@router.post("/start-session", response_model=StartSessionResponse, status_code=201)
def start_session(
    payload: StartSessionRequest,
    service: AdaptiveSessionService = Depends(get_adaptive_session_service),
) -> StartSessionResponse:
    """Create a new adaptive session and return its first question."""

    return service.start_session(payload)


@router.get("/next-question/{session_id}", response_model=NextQuestionResponse)
def next_question(
    session_id: str,
    service: AdaptiveSessionService = Depends(get_adaptive_session_service),
) -> NextQuestionResponse:
    """Return the next adaptive question for an existing session."""

    return service.next_question(session_id)


@router.post("/submit-answer", response_model=SubmitAnswerResponse)
def submit_answer(
    payload: SubmitAnswerRequest,
    service: AdaptiveSessionService = Depends(get_adaptive_session_service),
) -> SubmitAnswerResponse:
    """Submit an answer, update ability, and return correctness and next question."""

    return service.submit_answer(payload)

