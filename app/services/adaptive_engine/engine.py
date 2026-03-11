"""Placeholder for the 1D adaptive testing algorithm. Not implemented yet."""

from app.models.schemas import QuestionItem
from app.utils.logging import get_logger

logger = get_logger(__name__)


class AdaptiveEngine:
    """
    1D Adaptive Testing Engine.

    Selects the next question based on the student's current ability estimate.
    Algorithm (e.g. CAT, IRT-based selection) is to be implemented later.
    """

    def get_next_question(
        self,
        ability_estimate: float,
        administered_item_ids: list[str],
        item_bank: list[QuestionItem],
    ) -> QuestionItem | None:
        """
        Choose the next item to administer given current ability and item bank.

        Args:
            ability_estimate: Current estimate of student ability (e.g. theta).
            administered_item_ids: IDs of items already shown (to exclude).
            item_bank: Pool of available questions.

        Returns:
            Next question to present, or None if no suitable item or bank exhausted.
        """
        # Placeholder: algorithm not implemented. Filter to unadministered only.
        available = [q for q in item_bank if q.id not in administered_item_ids]
        if not available:
            logger.debug("adaptive_engine_no_items", ability_estimate=ability_estimate)
            return None
        # Naive fallback: return first available (replace with real selection later).
        return available[0]
