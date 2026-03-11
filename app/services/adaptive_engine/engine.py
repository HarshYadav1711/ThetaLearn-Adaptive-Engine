"""Service-layer facade for the core adaptive engine."""

from app.core.adaptive_engine import AdaptiveEngine as CoreAdaptiveEngine, AbilityState
from app.models.schemas import Question


class AdaptiveEngine(CoreAdaptiveEngine):
    """Backwards-compatible wrapper around the core engine used by services."""

    def get_next_question(
        self,
        ability_estimate: float,
        administered_item_ids: list[str],
        item_bank: list[Question],
    ) -> Question | None:
        state = AbilityState(theta=ability_estimate)
        return super().select_next_question(
            ability=state,
            questions=item_bank,
            administered_ids=administered_item_ids,
        )

