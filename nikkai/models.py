from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class VerifyStatus(str, Enum):
    VERIFIED  = "VERIFIED"   # 85-100 — claims match on-chain reality
    CREDIBLE  = "CREDIBLE"   # 70-84  — mostly consistent
    SUSPECT   = "SUSPECT"    # 50-69  — gaps between narrative and data
    FLAGGED   = "FLAGGED"    # 30-49  — significant discrepancies
    EXPOSED   = "EXPOSED"    # 0-29   — narrative is disconnected from reality


@dataclass
class TokenRecord:
    """A single on-chain observation for a token at a point in time."""
    token_ca: str
    timestamp: float
    market_cap: float
    holder_count: int
    volume_24h: float
    price_usd: float
    top10_holder_pct: float = 0.0   # % held by top 10 wallets (0-1)
    age_days: float = 0.0
    claims: list[str] = field(default_factory=list)  # stated narrative / social text

    def __post_init__(self) -> None:
        if self.market_cap < 0:
            raise ValueError("market_cap must be non-negative")
        if self.holder_count < 0:
            raise ValueError("holder_count must be non-negative")
        if self.volume_24h < 0:
            raise ValueError("volume_24h must be non-negative")
        if not (0.0 <= self.top10_holder_pct <= 1.0):
            raise ValueError("top10_holder_pct must be between 0 and 1")
        if self.age_days < 0:
            raise ValueError("age_days must be non-negative")


@dataclass
class ClaimScoreResult:
    score: float          # 0-100
    verified_claims: int
    unverified_claims: int
    contradiction_count: int
    summary: str = ""


@dataclass
class ConcentrationResult:
    score: float          # 0-100 (higher = better distributed)
    gini_coefficient: float
    top10_avg_pct: float
    is_decentralized: bool


@dataclass
class DecayResult:
    score: float          # 0-100 (higher = slower decay = healthier)
    half_life_days: float
    recovery_count: int
    sustained_interest: bool


@dataclass
class ConsistencyResult:
    score: float          # 0-100
    drift_events: int
    coherence_rate: float
    message_stability: bool


@dataclass
class VerifiedReport:
    token_ca: str
    verified_score: float
    verify_status: VerifyStatus
    claim_score: ClaimScoreResult
    concentration: ConcentrationResult
    decay: DecayResult
    consistency: ConsistencyResult
    analyzed_at: float = field(default_factory=time.time)
    llm_verdict: str = ""

    @property
    def is_trustworthy(self) -> bool:
        return self.verify_status in (VerifyStatus.VERIFIED, VerifyStatus.CREDIBLE)

    def to_dict(self) -> dict:
        return {
            "token_ca": self.token_ca,
            "verified_score": round(self.verified_score, 2),
            "verify_status": self.verify_status.value,
            "is_trustworthy": self.is_trustworthy,
            "breakdown": {
                "claim_score": round(self.claim_score.score, 2),
                "concentration": round(self.concentration.score, 2),
                "decay": round(self.decay.score, 2),
                "consistency": round(self.consistency.score, 2),
            },
            "llm_verdict": self.llm_verdict,
        }


def classify_verify(verified_score: float) -> VerifyStatus:
    if verified_score >= 85:
        return VerifyStatus.VERIFIED
    elif verified_score >= 70:
        return VerifyStatus.CREDIBLE
    elif verified_score >= 50:
        return VerifyStatus.SUSPECT
    elif verified_score >= 30:
        return VerifyStatus.FLAGGED
    return VerifyStatus.EXPOSED
