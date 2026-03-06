from __future__ import annotations

import json
import os
from typing import Optional

from nikkai.models import ClaimScoreResult
from nikkai.analyzers.claim_score import analyze_claim_score


class ClaimAgent:
    """LLM-enhanced claim verification with heuristic fallback."""

    SYSTEM_PROMPT = (
        "You are NikkAI's claim verifier. Analyze a Solana meme coin's stated claims "
        "and return JSON: {'verified': int, 'unverified': int, 'contradictions': int, "
        "'score': float (0-100), 'summary': str}. "
        "Score based on how many claims have verifiable backing vs empty promises."
    )

    def __init__(self, api_key: Optional[str] = None) -> None:
        self._client = None
        key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if key:
            try:
                import anthropic
                self._client = anthropic.Anthropic(api_key=key)
            except ImportError:
                pass

    def analyze(self, records) -> ClaimScoreResult:
        all_claims = [c for r in records for c in r.claims]
        if self._client and all_claims:
            try:
                return self._llm_analyze(all_claims, records)
            except Exception:
                pass
        return analyze_claim_score(records)

    def _llm_analyze(self, claims: list[str], records) -> ClaimScoreResult:
        combined = "\n".join(claims[:15])
        msg = self._client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=256,
            system=self.SYSTEM_PROMPT,
            messages=[{"role": "user", "content": f"Verify these claims:\n{combined}"}],
        )
        raw = msg.content[0].text
        try:
            start, end = raw.find("{"), raw.rfind("}") + 1
            data = json.loads(raw[start:end])
            llm_score = float(data.get("score", 50))
        except (json.JSONDecodeError, ValueError, KeyError):
            return analyze_claim_score(records)

        heuristic = analyze_claim_score(records)
        blended = (llm_score * 0.55) + (heuristic.score * 0.45)

        return ClaimScoreResult(
            score=round(blended, 2),
            verified_claims=data.get("verified", heuristic.verified_claims),
            unverified_claims=data.get("unverified", heuristic.unverified_claims),
            contradiction_count=data.get("contradictions", heuristic.contradiction_count),
            summary=data.get("summary", heuristic.summary),
        )
