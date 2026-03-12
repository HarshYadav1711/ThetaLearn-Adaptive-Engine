"""AI-powered (optional) study plan generator.

The default behavior is rule-based so the system works without any API key.
If an OpenAI-compatible key is available and the ``openai`` library is
installed, a small LLM-backed provider is used instead.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, List, Mapping, Sequence

from app.utils.logging import get_logger
from app.services.weakness_analyzer import analyze_weaknesses

logger = get_logger(__name__)


@dataclass(slots=True)
class StudyPlanInput:
    """Inputs describing the learner's current state."""

    ability_score: float  # 0.1–1.0
    incorrect_topics: Sequence[str]
    max_difficulty_reached: float  # 0.1–1.0
    topic_accuracy: Mapping[str, float] | None = None
    weak_topics: Sequence[str] | None = None


@dataclass(slots=True)
class StudyPlanStep:
    """Single step in a short study plan."""

    title: str
    description: str


class StudyPlanProvider(ABC):
    """Pluggable interface for study plan generation."""

    @abstractmethod
    def generate(self, data: StudyPlanInput) -> List[StudyPlanStep]:
        """Generate a 3-step study plan."""


class HeuristicStudyPlanProvider(StudyPlanProvider):
    """Default, fully local provider that does not require any API key."""

    def generate(self, data: StudyPlanInput) -> List[StudyPlanStep]:
        # Prefer analyzer-derived weak topics when available; otherwise fall
        # back to the raw incorrect_topics list.
        source_topics = data.weak_topics if data.weak_topics is not None else data.incorrect_topics
        topics = list(dict.fromkeys(t.strip() for t in source_topics if t.strip()))
        primary_topic = topics[0] if topics else "core skills"
        difficulty_band = self._difficulty_band(data.ability_score)

        steps: list[StudyPlanStep] = []

        # Step 1: Diagnose and review foundations.
        steps.append(
            StudyPlanStep(
                title=f"Rebuild foundations in {primary_topic}",
                description=(
                    f"Spend 20–30 minutes revisiting key concepts in {primary_topic}. "
                    f"Focus on worked examples slightly below your current ability "
                    f"(difficulty ≈ {max(data.ability_score - 0.1, 0.1):.2f}). "
                    "Summarize 3–5 patterns you keep seeing in mistakes."
                ),
            )
        )

        # Step 2: Targeted practice on weak topics.
        secondary_topics = topics[1:3] if len(topics) > 1 else []
        topic_list = ", ".join([primary_topic] + secondary_topics) if topics else "your weakest topics"
        steps.append(
            StudyPlanStep(
                title=f"Deliberate practice on {difficulty_band} problems",
                description=(
                    f"Solve 8–12 problems focused on {topic_list}. "
                    f"Aim for questions around your current level "
                    f"(difficulty ≈ {data.ability_score:.2f}) with a mix of a few easier "
                    f"({max(data.ability_score - 0.1, 0.1):.2f}) and a few harder "
                    f"({min(data.ability_score + 0.1, 1.0):.2f}) items. "
                    "After each problem, write one sentence about why the correct "
                    "answer is right and why the wrong options are wrong."
                ),
            )
        )

        # Step 3: Consolidate and stretch difficulty.
        steps.append(
            StudyPlanStep(
                title="Review errors and stretch to higher difficulty",
                description=(
                    "Review every problem you missed, especially on your weakest topics. "
                    f"Then attempt 3–5 harder questions up to difficulty "
                    f"{min(max(data.max_difficulty_reached, data.ability_score + 0.15), 1.0):.2f}. "
                    "For each, note what new idea or pattern you learned. "
                    "End the session by writing a 3-bullet summary of what to watch for next time."
                ),
            )
        )

        return steps

    @staticmethod
    def _difficulty_band(ability: float) -> str:
        if ability < 0.3:
            return "fundamental"
        if ability < 0.6:
            return "intermediate"
        if ability < 0.85:
            return "advanced"
        return "challenge-level"


class OpenAIStudyPlanProvider(StudyPlanProvider):
    """Optional OpenAI-compatible provider.

    This is only used when an API key is available and the ``openai`` package
    can be imported. Any failure falls back to the heuristic provider.
    """

    def __init__(self, api_key: str, model: str = "gpt-4o-mini") -> None:
        self._api_key = api_key
        self._model = model

    def generate(self, data: StudyPlanInput) -> List[StudyPlanStep]:
        try:
            from openai import OpenAI  # type: ignore[import]
        except Exception as exc:  # pragma: no cover - defensive
            logger.warning("openai_not_available_falling_back", error=str(exc))
            return HeuristicStudyPlanProvider().generate(data)

        client = OpenAI(api_key=self._api_key)
        weak_topics = data.weak_topics if data.weak_topics is not None else data.incorrect_topics
        topics_str = ", ".join(weak_topics) if weak_topics else "no specific topics"

        topic_accuracy_lines: List[str] = []
        if data.topic_accuracy:
            for topic, acc in sorted(data.topic_accuracy.items()):
                topic_accuracy_lines.append(f"  - {topic}: {acc:.2f}")
        topic_accuracy_block = "\n".join(topic_accuracy_lines) if topic_accuracy_lines else "  (not available)"

        prompt = (
            "You are an expert SAT/GRE tutor. Generate a concise 3-step study plan.\n\n"
            f"- Ability score (0.1–1.0): {data.ability_score:.2f}\n"
            f"- Highest difficulty reached (0.1–1.0): {data.max_difficulty_reached:.2f}\n"
            f"- Weak topics (accuracy < 0.60): {topics_str}\n"
            "- Topic accuracy by topic:\n"
            f"{topic_accuracy_block}\n\n"
            "Return exactly 3 numbered steps. Each step should have a short title "
            "followed by a colon and then a 1–2 sentence description.\n"
            "Example format:\n"
            "1. Title one: description...\n"
            "2. Title two: description...\n"
            "3. Title three: description...\n"
        )

        try:
            response = client.chat.completions.create(
                model=self._model,
                messages=[
                    {
                        "role": "system",
                        "content": "You create targeted, practical study plans for test preparation.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.4,
            )
            content = response.choices[0].message.content or ""
        except Exception as exc:  # pragma: no cover - network/credential issues
            logger.warning("openai_study_plan_failed_falling_back", error=str(exc))
            return HeuristicStudyPlanProvider().generate(data)

        return self._parse_steps_from_text(content, fallback_data=data)

    @staticmethod
    def _parse_steps_from_text(text: str, fallback_data: StudyPlanInput) -> List[StudyPlanStep]:
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        steps: list[StudyPlanStep] = []

        for line in lines:
            if len(steps) >= 3:
                break
            # Accept formats like "1. Title: description" or "1) Title - description"
            cleaned = line.lstrip("0123456789. )-").strip()
            if ":" in cleaned:
                title, desc = cleaned.split(":", 1)
            elif " - " in cleaned:
                title, desc = cleaned.split(" - ", 1)
            else:
                title, desc = cleaned, ""
            steps.append(StudyPlanStep(title=title.strip(), description=desc.strip()))

        if len(steps) != 3:
            logger.warning("openai_study_plan_unparsable_falling_back", step_count=len(steps))
            return HeuristicStudyPlanProvider().generate(fallback_data)

        return steps


class StudyPlanService:
    """Facade used by the rest of the application to generate study plans."""

    def __init__(self, provider: StudyPlanProvider | None = None) -> None:
        from os import getenv

        if provider is not None:
            self._provider = provider
        else:
            api_key = getenv("OPENAI_API_KEY")
            if api_key:
                logger.info("study_plan_openai_enabled")
                self._provider = OpenAIStudyPlanProvider(api_key=api_key)
            else:
                logger.info("study_plan_openai_disabled_using_heuristic")
                self._provider = HeuristicStudyPlanProvider()

    def generate_plan(
        self,
        ability_score: float,
        incorrect_topics: Sequence[str],
        max_difficulty_reached: float,
        topic_accuracy: Mapping[str, float] | None = None,
        weak_topics: Sequence[str] | None = None,
    ) -> List[StudyPlanStep]:
        """Generate a 3-step plan using the configured provider.

        This method can be driven by either raw incorrect_topics or by
        analyzer-derived ``topic_accuracy`` and ``weak_topics``.
        """

        data = StudyPlanInput(
            ability_score=ability_score,
            incorrect_topics=incorrect_topics,
            max_difficulty_reached=max_difficulty_reached,
            topic_accuracy=topic_accuracy,
            weak_topics=weak_topics,
        )
        return self._provider.generate(data)

    def generate_plan_from_responses(
        self,
        ability_score: float,
        responses: Sequence[Mapping[str, object]],
        max_difficulty_reached: float,
    ) -> List[StudyPlanStep]:
        """Convenience helper: derive weaknesses from responses then generate a plan.

        Uses the weakness analyzer to compute per-topic accuracy and weak topics,
        then passes that structured information to the underlying provider (LLM
        or heuristic).
        """

        analysis = analyze_weaknesses(responses)
        topic_accuracy: Dict[str, float] = analysis["topic_accuracy"]
        weak_topics: List[str] = analysis["weak_topics"]

        return self.generate_plan(
            ability_score=ability_score,
            incorrect_topics=weak_topics,
            max_difficulty_reached=max_difficulty_reached,
            topic_accuracy=topic_accuracy,
            weak_topics=weak_topics,
        )