from collections import defaultdict
from typing import Dict, Iterable, List, Mapping, TypedDict


class WeaknessAnalysis(TypedDict):
    """Structured summary of topic performance for a session."""

    topic_accuracy: Dict[str, float]
    weak_topics: List[str]


def analyze_weaknesses(responses: Iterable[Mapping[str, object]]) -> WeaknessAnalysis:
    """Analyze responses and compute per-topic accuracy and weak topics.

    Each response is expected to expose at least:
    - ``topic``: topic name (str)
    - ``correct``: bool indicating whether the response was correct

    Topics with accuracy strictly below 0.6 (60%) are considered weak.
    The logic is purely deterministic and order-independent.
    """

    topic_stats: Dict[str, Dict[str, int]] = defaultdict(lambda: {"correct": 0, "total": 0})

    for r in responses:
        topic = str(r.get("topic", "")).strip()
        if not topic:
            continue
        topic_stats[topic]["total"] += 1
        if bool(r.get("correct")):
            topic_stats[topic]["correct"] += 1

    topic_accuracy: Dict[str, float] = {}
    for topic, stats in topic_stats.items():
        if stats["total"] == 0:
            continue
        accuracy = stats["correct"] / stats["total"]
        topic_accuracy[topic] = round(accuracy, 2)

    weak_topics: List[str] = [topic for topic, acc in topic_accuracy.items() if acc < 0.6]

    return WeaknessAnalysis(topic_accuracy=topic_accuracy, weak_topics=weak_topics)