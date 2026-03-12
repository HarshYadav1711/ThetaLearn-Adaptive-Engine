"""Analytics endpoints for adaptive sessions."""

from fastapi import APIRouter, Depends

from app.api.deps import get_analytics_service
from app.models.schemas import AbilityHistoryEntry
from app.services.analytics_service import AnalyticsService, SessionAnalytics

router = APIRouter()


class TopicAccuracyResponse(dict):
    """Type alias marker for topic→accuracy mappings."""


class HardestQuestionSummary(dict):
    """Minimal hardest-question summary for analytics responses."""


@router.get("/analytics/{session_id}")
def get_session_analytics(
    session_id: str,
    service: AnalyticsService = Depends(get_analytics_service),
) -> dict:
    """Return per-session analytics: ability progression, topic accuracy, hardest question."""

    result: SessionAnalytics = service.analyze_session(session_id)

    ability_progression = [
        AbilityHistoryEntry(
            question_id=e.question_id,
            ability_before=e.ability_before,
            ability_after=e.ability_after,
            difficulty=e.difficulty,
            correctness=e.correctness,
        ).model_dump()
        for e in result.ability_progression
    ]

    hardest = None
    if result.hardest_question is not None:
        q = result.hardest_question
        hardest = {
            "question_id": q.id,
            "difficulty": q.difficulty,
            "topic": q.topic,
        }

    return {
        "session_id": session_id,
        "ability_progression": ability_progression,
        "topic_accuracy": result.topic_accuracy,
        "hardest_question": hardest,
    }

