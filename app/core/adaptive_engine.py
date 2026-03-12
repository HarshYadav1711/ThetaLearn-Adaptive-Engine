"""Simplified 1D adaptive testing engine using an IRT-inspired heuristic.

This module is deliberately small and explainable. It keeps ability scores in the
closed interval [0.1, 1.0] and selects questions whose difficulty is closest to
current ability.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

from app.models.schemas import Question
from app.utils.logging import get_logger

logger = get_logger(__name__)


@dataclass(slots=True)
class AbilityState:
    """Immutable view of a learner's current ability.

    Attributes:
        theta: Current ability estimate in [0.1, 1.0].
    """

    theta: float


class AdaptiveEngine:
    """1D adaptive engine with a simple, IRT-inspired update rule.

    The engine exposes three core operations:
    - ``initial_ability`` to start a session.
    - ``update_ability`` to incorporate the result of each answer.
    - ``select_next_question`` to choose the next item from a bank.
    """

    MIN_ABILITY: float = 0.1
    MAX_ABILITY: float = 1.0
    START_ABILITY: float = 0.5

    def initial_ability(self) -> AbilityState:
        """Return the starting ability state for a new learner."""

        return AbilityState(theta=self.START_ABILITY)

    def update_ability(
        self,
        current: AbilityState,
        question_difficulty: float,
        is_correct: bool,
    ) -> AbilityState:
        """Update ability using a small, difficulty-aware step.

        Heuristic:
        - The step size is largest when the question difficulty is close to the
          current ability and shrinks as they are farther apart.
        - Correct answers move the ability toward the question's difficulty.
        - Incorrect answers move the ability away from the question's difficulty.
        """

        theta = current.theta
        difficulty = self._clamp(question_difficulty, self.MIN_ABILITY, self.MAX_ABILITY)

        distance = abs(theta - difficulty)
        discrimination = 1.0 - min(distance, 0.9)

        base_step = 0.08
        step = base_step * discrimination

        if is_correct:
            direction = 1.0 if difficulty >= theta else 0.7
            new_theta = theta + step * direction
        else:
            direction = 1.0 if difficulty <= theta else 0.7
            new_theta = theta - step * direction

        clamped = self._clamp(new_theta, self.MIN_ABILITY, self.MAX_ABILITY)
        logger.debug(
            "adaptive_ability_updated",
            old_theta=theta,
            question_difficulty=difficulty,
            is_correct=is_correct,
            new_theta=clamped,
        )
        return AbilityState(theta=clamped)

    def select_next_question(
        self,
        ability: AbilityState,
        questions: Sequence[Question],
        administered_ids: Iterable[str],
    ) -> Question | None:
        """Pick the next question whose difficulty is closest to current ability.

        Args:
            ability: Current ability state.
            questions: Candidate questions (e.g. from QuestionService).
            administered_ids: Question ids that have already been shown.
        """

        # 1. Filter out any questions that have already been administered in
        # this session. This guarantees we never repeat items.
        administered = set(administered_ids)
        candidates = [q for q in questions if q.id not in administered]
        if not candidates:
            logger.debug("adaptive_no_candidates", theta=ability.theta)
            return None

        # 2. Rank remaining questions by absolute distance from the learner's
        # current ability. 3. Select the closest match, using question id as a
        # secondary sort key to keep selection deterministic when there are
        # ties in distance.
        target = ability.theta
        ranked = sorted(
            candidates,
            key=lambda q: (abs(q.difficulty - target), q.id),
        )
        selected = ranked[0]
        logger.debug(
            "adaptive_question_selected",
            theta=target,
            question_id=selected.id,
            difficulty=selected.difficulty,
        )
        return selected

    @staticmethod
    def _clamp(value: float, low: float, high: float) -> float:
        """Clamp value to [low, high]."""

        return max(low, min(high, value))

