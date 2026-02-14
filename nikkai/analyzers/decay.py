from __future__ import annotations

import math
import statistics
from typing import Sequence

from nikkai.models import DecayResult, TokenRecord


def analyze_decay(records: Sequence[TokenRecord]) -> DecayResult:
    """Measures how fast trading interest decays after price events."""
    if len(records) < 2:
        return DecayResult(score=50.0, half_life_days=30.0,
                           recovery_count=0, sustained_interest=False)

    sorted_recs = sorted(records, key=lambda r: r.timestamp)
    volumes = [r.volume_24h for r in sorted_recs]

    # detect recovery events: volume drops then recovers (healthy)
    recovery_count = 0
    for i in range(2, len(volumes)):
        if volumes[i - 1] < volumes[i - 2] * 0.7 and volumes[i] > volumes[i - 1] * 1.3:
            recovery_count += 1

    # half-life: estimate from volume decay curve
    # find the first peak and measure how long it takes to drop to 50%
    peak_vol = max(volumes)
    peak_idx = volumes.index(peak_vol)
    half_vol = peak_vol * 0.5
    half_life_days = 30.0  # default: assume 30 days

    day_seconds = 86400.0
    if peak_idx < len(volumes) - 1:
        for i in range(peak_idx + 1, len(volumes)):
            if volumes[i] <= half_vol:
                elapsed = (sorted_recs[i].timestamp - sorted_recs[peak_idx].timestamp) / day_seconds
                half_life_days = max(1.0, elapsed)
                break

    # sustained interest: coefficient of variation < 1.0 (consistent, not spiky)
    nonzero = [v for v in volumes if v > 0]
    if len(nonzero) >= 2:
        cv = statistics.stdev(nonzero) / statistics.mean(nonzero)
        sustained_interest = cv < 1.0
    else:
        sustained_interest = False

    # score: longer half-life = slower decay = healthier
    # 90+ days → 100, 30 days → 60, 7 days → 20, 1 day → 5
    if half_life_days >= 90:
        half_life_score = 100.0
    elif half_life_days >= 30:
        half_life_score = 60.0 + (half_life_days - 30) / 60 * 40
    elif half_life_days >= 7:
        half_life_score = 20.0 + (half_life_days - 7) / 23 * 40
    else:
        half_life_score = max(0.0, half_life_days * 3)

    recovery_bonus = min(20.0, recovery_count * 5)
    sustained_bonus = 10.0 if sustained_interest else 0.0
    score = min(100.0, max(0.0, half_life_score + recovery_bonus + sustained_bonus))

    return DecayResult(
        score=score,
        half_life_days=round(half_life_days, 1),
        recovery_count=recovery_count,
        sustained_interest=sustained_interest,
    )
