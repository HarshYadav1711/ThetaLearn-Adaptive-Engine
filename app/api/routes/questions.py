"""Question bank endpoints. All access via QuestionService."""

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_question_service
from app.models.schemas import Question
from app.services.question import QuestionService

router = APIRouter()


@router.get("", response_model=list[Question])
def list_questions(
    topic: str | None = Query(default=None, description="Filter by topic"),
    min_difficulty: float | None = Query(default=None, ge=0.1, le=1.0),
    max_difficulty: float | None = Query(default=None, ge=0.1, le=1.0),
    limit: int = Query(default=100, ge=1, le=500),
    service: QuestionService = Depends(get_question_service),
) -> list[Question]:
    """List questions, optionally filtered by topic or difficulty range."""
    if topic:
        return service.list_by_topic(topic, limit=limit)
    if min_difficulty is not None and max_difficulty is not None:
        return service.list_by_difficulty(min_difficulty, max_difficulty, limit=limit)
    return service.list_all(limit=limit)


@router.get("/{question_id}", response_model=Question)
def get_question(
    question_id: str,
    service: QuestionService = Depends(get_question_service),
) -> Question:
    """Get a single question by ID."""
    return service.get_by_id(question_id)
