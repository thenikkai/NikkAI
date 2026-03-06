from __future__ import annotations

from typing import Optional, Sequence

from nikkai.agents.claim_agent import ClaimAgent
from nikkai.agents.verdict_agent import VerdictAgent
from nikkai.analyzers import (
    analyze_claim_score,
    analyze_concentration,
    analyze_decay,
    analyze_consistency,
)
from nikkai.models import (
    TokenRecord,
    VerifiedReport,
    VerifyStatus,
    classify_verify,
)
from nikkai.utils.cache import SimpleCache
from nikkai.utils.logger import get_logger

logger = get_logger(__name__)

_WEIGHTS = {
    "claim_score":   0.35,
    "concentration": 0.25,
    "decay":         0.20,
    "consistency":   0.20,
}


class NikkEngine:
    """NikkAI credibility verification engine. Don't trust. Verify."""

    def __init__(self, api_key: Optional[str] = None) -> None:
        self._claim_agent = ClaimAgent(api_key=api_key)
        self._verdict_agent = VerdictAgent(api_key=api_key)
        self._cache = SimpleCache()

    def verify(
        self,
        token_ca: str,
        records: Sequence[TokenRecord],
    ) -> VerifiedReport:
        cache_key = f"{token_ca}:{len(records)}"
        cached = self._cache.get(cache_key)
        if cached is not None:
            return cached

        if not records:
            raise ValueError("At least one record is required")

        sorted_recs = sorted(records, key=lambda r: r.timestamp)

        claim_result = self._claim_agent.analyze(sorted_recs)
        conc_result = analyze_concentration(sorted_recs)
        decay_result = analyze_decay(sorted_recs)
        cons_result = analyze_consistency(sorted_recs)

        verified_score = (
            claim_result.score    * _WEIGHTS["claim_score"]
            + conc_result.score   * _WEIGHTS["concentration"]
            + decay_result.score  * _WEIGHTS["decay"]
            + cons_result.score   * _WEIGHTS["consistency"]
        )
        verified_score = round(min(100.0, max(0.0, verified_score)), 2)
        verify_status = classify_verify(verified_score)

        report = VerifiedReport(
            token_ca=token_ca,
            verified_score=verified_score,
            verify_status=verify_status,
            claim_score=claim_result,
            concentration=conc_result,
            decay=decay_result,
            consistency=cons_result,
        )
        report.llm_verdict = self._verdict_agent.verdict(report)
        self._cache.set(cache_key, report)

        logger.info(
            "verified %s → %s (%.1f)", token_ca[:8], verify_status.value, verified_score
        )
        return report

    def batch_verify(
        self,
        tokens: dict[str, Sequence[TokenRecord]],
    ) -> dict[str, VerifiedReport]:
        results = {}
        for ca, recs in tokens.items():
            try:
                results[ca] = self.verify(ca, recs)
            except Exception as exc:
                logger.warning("failed to verify %s: %s", ca, exc)
        return results

    def rank(
        self,
        tokens: dict[str, Sequence[TokenRecord]],
    ) -> list[tuple[str, VerifiedReport]]:
        reports = self.batch_verify(tokens)
        return sorted(reports.items(), key=lambda x: x[1].verified_score, reverse=True)
