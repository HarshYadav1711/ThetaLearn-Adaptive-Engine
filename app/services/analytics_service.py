"""Analytics service for per-session adaptive testing metrics."""

from collections import Counter, defaultdict
from typing import Dict, List

from app.models.schemas import AbilityHistoryEntry, Question, UserSession
from app.services.question import QuestionService
from app.services.user_session import UserSessionService


class SessionAnalytics:
    """Simple container for analytics results."""

    def __init__(
        self,
        ability_progression: List[AbilityHistoryEntry],
        topic_accuracy: Dict[str, float],
        hardest_question: Question | None,
    ) -> None:
        self.ability_progression = ability_progression
        self.topic_accuracy = topic_accuracy
        self.hardest_question = hardest_question


class AnalyticsService:
    """Compute analytics for a single adaptive session."""

    def __init__(self) -> None:
        self._sessions = UserSessionService()
        self._questions = QuestionService()

    def analyze_session(self, session_id: str) -> SessionAnalytics:
        session: UserSession = self._sessions.get_by_id(session_id)
        history: List[AbilityHistoryEntry] = list(session.ability_history)

        # Build a lookup of questions referenced in ability_history.
        question_ids = {entry.question_id for entry in history}
        question_by_id: Dict[str, Question] = {}
        for qid in question_ids:
            # Let NotFoundError bubble up if data is inconsistent.
            question_by_id[qid] = self._questions.get_by_id(qid)

        # Topic accuracy: correct / total per topic.
        per_topic_correct: Dict[str, int] = defaultdict(int)
        per_topic_total: Dict[str, int] = defaultdict(int)
        for entry in history:
            q = question_by_id.get(entry.question_id)
            if not q:
                continue
            topic = q.topic
            per_topic_total[topic] += 1
            if entry.correctness:
                per_topic_correct[topic] += 1

        topic_accuracy: Dict[str, float] = {}
        for topic, total in per_topic_total.items():
            if total > 0:
                topic_accuracy[topic] = per_topic_correct[topic] / total

        # Hardest question attempted: highest difficulty among history questions.
        hardest_question: Question | None = None
        if question_by_id:
            hardest_question = max(question_by_id.values(), key=lambda q: q.difficulty)

        return SessionAnalytics(
            ability_progression=history,
            topic_accuracy=topic_accuracy,
            hardest_question=hardest_question,
        )

