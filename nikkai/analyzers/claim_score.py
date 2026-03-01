from __future__ import annotations

import re
from typing import Sequence

from nikkai.models import ClaimScoreResult, TokenRecord

# Verifiable claims — things that have on-chain or objective proof
_VERIFIED_PATTERNS = [
    r"\b(lp\s*locked|liquidity\s*locked)\b",
    r"\b(audit(ed)?|contract\s*verified)\b",
    r"\b(renounced|ownership\s*renounced)\b",
    r"\b(burned|burn\s*address|tokens?\s*burned)\b",
    r"\b(open[- ]source|github\.com)\b",
    r"\b(doxx(ed)?|team\s*doxx)\b",
    r"\b(dao|governance\s*vote)\b",
    r"\b(vesting|locked\s*\d+\s*(months?|years?))\b",
]

# Claims that contradict verifiability — hype language without evidence
_CONTRADICTION_PATTERNS = [
    r"\b(100x|1000x|guaranteed)\b",
    r"\b(safe|safu)\b.{0,30}\b(no\s*rug|no\s*dump)\b",
    r"\b(no\s*tax|0\s*%\s*tax)\b.{0,40}\b(buy|sell)\b",
    r"\bnext\s+(shib|doge|pepe|bonk)\b",
    r"\b(insider|alpha|exclusive)\s*(call|group|info)\b",
    r"\bwhitelist\s*(only|exclusive)\b",
]

# Unverifiable claims — stated but can't be checked without real data
_UNVERIFIED_PATTERNS = [
    r"\b(roadmap|coming\s*soon|q[1-4]\s*2\d{3})\b",
    r"\b(partnership|collab(oration)?)\b",
    r"\b(cex\s*listing|listed\s*on)\b",
    r"\b(nft|marketplace|staking)\b.{0,20}\b(soon|planned|upcoming)\b",
    r"\b(utility|use\s*case)\b",
]

_VER_RE = [re.compile(p, re.IGNORECASE) for p in _VERIFIED_PATTERNS]
_CON_RE = [re.compile(p, re.IGNORECASE) for p in _CONTRADICTION_PATTERNS]
_UNV_RE = [re.compile(p, re.IGNORECASE) for p in _UNVERIFIED_PATTERNS]


def _match_count(text: str, patterns: list[re.Pattern]) -> int:
    return sum(1 for p in patterns if p.search(text))


def analyze_claim_score(records: Sequence[TokenRecord]) -> ClaimScoreResult:
    all_claims = [c for r in records for c in r.claims]

    if not all_claims:
        return ClaimScoreResult(
            score=50.0, verified_claims=0, unverified_claims=0,
            contradiction_count=0, summary="No claims to evaluate"
        )

    verified = sum(_match_count(c, _VER_RE) for c in all_claims)
    unverified = sum(_match_count(c, _UNV_RE) for c in all_claims)
    contradictions = sum(_match_count(c, _CON_RE) for c in all_claims)

    total = verified + unverified + contradictions
    if total == 0:
        base = 50.0
    else:
        base = (verified / total) * 100

    # contradictions are weighted heavier — they actively undermine trust
    contradiction_penalty = min(40.0, contradictions * 8)
    score = max(0.0, min(100.0, base - contradiction_penalty))

    if score >= 70:
        summary = "Claims are largely backed by verifiable on-chain signals"
    elif score >= 40:
        summary = "Mix of verifiable and unverifiable claims detected"
    else:
        summary = "High contradiction density — claims undermine credibility"

    return ClaimScoreResult(
        score=score,
        verified_claims=verified,
        unverified_claims=unverified,
        contradiction_count=contradictions,
        summary=summary,
    )
