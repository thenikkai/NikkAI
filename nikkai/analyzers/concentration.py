from __future__ import annotations

import statistics
from typing import Sequence

from nikkai.models import ConcentrationResult, TokenRecord


def _gini(values: list[float]) -> float:
    """Compute Gini coefficient. 0 = perfect equality, 1 = total concentration."""
    if not values or len(values) == 1:
        return 0.0
    sorted_v = sorted(values)
    n = len(sorted_v)
    total = sum(sorted_v)
    if total == 0:
        return 0.0
    cumulative = sum((i + 1) * v for i, v in enumerate(sorted_v))
    return (2 * cumulative) / (n * total) - (n + 1) / n


def analyze_concentration(records: Sequence[TokenRecord]) -> ConcentrationResult:
    if not records:
        return ConcentrationResult(score=0.0, gini_coefficient=1.0,
                                   top10_avg_pct=1.0, is_decentralized=False)

    top10_values = [r.top10_holder_pct for r in records if r.top10_holder_pct > 0]

    if not top10_values:
        # no concentration data — neutral
        return ConcentrationResult(score=50.0, gini_coefficient=0.5,
                                   top10_avg_pct=0.5, is_decentralized=True)

    top10_avg = statistics.mean(top10_values)

    # use top10 as proxy for gini: if top 10 hold X%, approximate gini
    # gini ≈ top10_pct * 0.9 (heuristic for meme coin distribution)
    gini = min(1.0, top10_avg * 0.9)

    # score: lower concentration = higher score
    # top10 < 20% → excellent, < 40% → good, < 60% → suspect, > 80% → exposed
    if top10_avg <= 0.20:
        score = 90.0 + (0.20 - top10_avg) * 50
    elif top10_avg <= 0.40:
        score = 70.0 + (0.40 - top10_avg) * 100
    elif top10_avg <= 0.60:
        score = 40.0 + (0.60 - top10_avg) * 150
    else:
        score = max(0.0, 40.0 - (top10_avg - 0.60) * 100)

    score = min(100.0, max(0.0, score))
    is_decentralized = top10_avg <= 0.50

    return ConcentrationResult(
        score=score,
        gini_coefficient=round(gini, 4),
        top10_avg_pct=round(top10_avg, 4),
        is_decentralized=is_decentralized,
    )
