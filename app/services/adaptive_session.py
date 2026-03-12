"""Service orchestrating sessions, questions, and the adaptive engine."""

from typing import Tuple

from app.core.adaptive_engine import AdaptiveEngine, AbilityState
from app.models.schemas import (
    AdaptiveQuestionEnvelope,
    NextQuestionResponse,
    StartSessionRequest,
    StartSessionResponse,
    SubmitAnswerRequest,
    SubmitAnswerResponse,
    UserSessionCreate,
    UserSessionUpdate,
    AbilityHistoryEntry,
)
from app.services.question import QuestionService
from app.services.user_session import UserSessionService
from app.utils.errors import ValidationError


class AdaptiveSessionService:
    """High-level operations for adaptive testing workflows."""

    def __init__(self) -> None:
        self._engine = AdaptiveEngine()
        self._session_service = UserSessionService()
        self._question_service = QuestionService()

    # --- Session lifecycle ---

    def start_session(self, payload: StartSessionRequest) -> StartSessionResponse:
        """Create a new session and return its first question."""

        session = self._session_service.create(UserSessionCreate(session_id=payload.session_id))
        ability = AbilityState(theta=session.ability_score)
        question, completed = self._select_and_assign_next_question(session_id=session.id, ability=ability)

        return StartSessionResponse(
            session_id=session.id,
            ability_score=ability.theta,
            question=question,
            completed=completed,
        )

    def next_question(self, session_id: str) -> NextQuestionResponse:
        """Return the next adaptive question for a session."""

        session = self._session_service.get_by_id(session_id)
        ability = AbilityState(theta=session.ability_score)
        question, completed = self._select_and_assign_next_question(session_id=session.id, ability=ability)

        return NextQuestionResponse(
            session_id=session.id,
            ability_score=ability.theta,
            question=question,
            completed=completed,
        )

    def submit_answer(self, payload: SubmitAnswerRequest) -> SubmitAnswerResponse:
        """Process an answer, update ability, and return next question."""

        session = self._session_service.get_by_id(payload.session_id)
        question = self._question_service.get_by_id(payload.question_id)

        if question.id in session.questions_answered:
            raise ValidationError(
                "Question has already been answered in this session.",
                details={"session_id": session.id, "question_id": question.id},
            )
        if session.current_question is not None and session.current_question != question.id:
            raise ValidationError(
                "Submitted question does not match the current question for this session.",
                details={
                    "session_id": session.id,
                    "current_question": session.current_question,
                    "question_id": question.id,
                },
            )

        correctness = payload.selected_answer == question.correct_answer
        ability_before = AbilityState(theta=session.ability_score)
        ability_after = self._engine.update_ability(
            current=ability_before,
            question_difficulty=question.difficulty,
            is_correct=correctness,
        )

        answered_ids = list(session.questions_answered)
        if question.id not in answered_ids:
            answered_ids.append(question.id)

        history = list(session.ability_history)
        history.append(
            AbilityHistoryEntry(
                question_id=question.id,
                ability_before=ability_before.theta,
                ability_after=ability_after.theta,
                difficulty=question.difficulty,
                correctness=correctness,
            )
        )

        next_question, completed = self._select_and_assign_next_question(
            session_id=session.id,
            ability=ability_after,
            already_answered_ids=answered_ids,
        )

        update = UserSessionUpdate(
            ability_score=ability_after.theta,
            questions_answered=answered_ids,
            ability_history=history,
            current_question=next_question.id if next_question else None,
            completed=completed,
        )
        self._session_service.update(session.id, update)

        return SubmitAnswerResponse(
            session_id=session.id,
            correctness=correctness,
            ability_score=ability_after.theta,
            question=next_question,
            completed=completed,
        )

    # --- Internals ---

    def _select_and_assign_next_question(
        self,
        session_id: str,
        ability: AbilityState,
        already_answered_ids: list[str] | None = None,
    ) -> Tuple[object | None, bool]:
        """Select the next question and update session's current_question/completed flags."""

        session = self._session_service.get_by_id(session_id)
        answered = already_answered_ids or list(session.questions_answered)
        if session.current_question:
            answered.append(session.current_question)

        bank = self._question_service.list_all()
        next_question = self._engine.select_next_question(
            ability=ability,
            questions=bank,
            administered_ids=answered,
        )

        completed = next_question is None
        update = UserSessionUpdate(
            current_question=next_question.id if next_question else None,
            completed=completed,
        )
        self._session_service.update(session.id, update)

        return next_question, completed

