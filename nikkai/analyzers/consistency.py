from __future__ import annotations

import re
import statistics
from typing import Sequence

from nikkai.models import ConsistencyResult, TokenRecord

# Theme anchors — a consistent project repeats these across time
_THEME_ANCHORS = [
    r"\b(defi|yield|staking)\b",
    r"\b(nft|collectible|pfp)\b",
    r"\b(gaming|play.{0,5}earn|gamefi)\b",
    r"\b(meme|community|culture)\b",
    r"\b(ai|machine\s*learning|llm)\b",
    r"\b(dao|governance)\b",
    r"\b(payments?|merchant|commerce)\b",
    r"\b(privacy|anon|stealth)\b",
]

_ANCHOR_RE = [re.compile(p, re.IGNORECASE) for p in _THEME_ANCHORS]


def _theme_vector(text: str) -> list[int]:
    return [1 if p.search(text) else 0 for p in _ANCHOR_RE]


def _cosine_sim(a: list[int], b: list[int]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    mag_a = sum(x * x for x in a) ** 0.5
    mag_b = sum(y * y for y in b) ** 0.5
    if mag_a == 0 or mag_b == 0:
        return 0.5  # no theme info — neutral
    return dot / (mag_a * mag_b)


def analyze_consistency(records: Sequence[TokenRecord]) -> ConsistencyResult:
    """Measures narrative consistency over time using theme-vector similarity."""
    all_claims_by_record = [r.claims for r in records]
    non_empty = [cs for cs in all_claims_by_record if cs]

    if len(non_empty) < 2:
        return ConsistencyResult(
            score=60.0, drift_events=0, coherence_rate=1.0, message_stability=True
        )

    vectors = [_theme_vector(" ".join(cs)) for cs in non_empty]

    # consecutive similarity
    similarities = [
        _cosine_sim(vectors[i], vectors[i + 1])
        for i in range(len(vectors) - 1)
    ]

    drift_threshold = 0.3
    drift_events = sum(1 for s in similarities if s < drift_threshold)

    coherence_rate = sum(similarities) / len(similarities) if similarities else 1.0

    try:
        sim_stdev = statistics.stdev(similarities) if len(similarities) >= 2 else 0.0
    except statistics.StatisticsError:
        sim_stdev = 0.0

    message_stability = sim_stdev < 0.3 and coherence_rate > 0.4

    base_score = coherence_rate * 80
    drift_penalty = drift_events * 10
    stability_bonus = 15.0 if message_stability else 0.0
    score = min(100.0, max(0.0, base_score - drift_penalty + stability_bonus))

    return ConsistencyResult(
        score=score,
        drift_events=drift_events,
        coherence_rate=round(coherence_rate, 4),
        message_stability=message_stability,
    )
