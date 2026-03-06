from __future__ import annotations

import os
from typing import Optional

from nikkai.models import VerifiedReport


class VerdictAgent:
    """LLM agent that delivers a hard verdict on a token's credibility."""

    SYSTEM_PROMPT = (
        "You are NikkAI — a ruthless credibility analyst for Solana meme coins. "
        "You don't follow hype. You follow data. "
        "Given a token's verified metrics, write ONE sentence verdict (under 20 words). "
        "Be direct. Be specific. State whether the token is credible or not, and why."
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

    def verdict(self, report: VerifiedReport) -> str:
        if self._client:
            try:
                return self._llm_verdict(report)
            except Exception:
                pass
        return self._heuristic_verdict(report)

    def _llm_verdict(self, report: VerifiedReport) -> str:
        prompt = (
            f"Token: {report.token_ca}\n"
            f"Verified Score: {report.verified_score:.1f}\n"
            f"Status: {report.verify_status.value}\n"
            f"Claim Score: {report.claim_score.score:.1f} — {report.claim_score.summary}\n"
            f"Concentration: {report.concentration.score:.1f} "
            f"(top10={report.concentration.top10_avg_pct:.1%})\n"
            f"Decay: {report.decay.score:.1f} "
            f"(half_life={report.decay.half_life_days:.0f}d)\n"
            f"Consistency: {report.consistency.score:.1f} "
            f"(drift={report.consistency.drift_events})"
        )
        msg = self._client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=64,
            system=self.SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        return msg.content[0].text.strip()

    def _heuristic_verdict(self, report: VerifiedReport) -> str:
        vs = report.verify_status.value
        sc = report.verified_score
        if report.concentration.top10_avg_pct > 0.70:
            return f"{vs}: dangerously concentrated ownership — exit risk is real."
        elif report.decay.half_life_days < 5:
            return f"{vs}: interest collapses within days — no sustained demand."
        elif report.claim_score.contradiction_count > 3:
            return f"{vs}: claims actively contradict verifiable data."
        elif sc >= 85:
            return f"{vs}: all credibility signals check out — data matches narrative."
        elif sc >= 70:
            return f"{vs}: minor inconsistencies present but overall story holds."
        elif sc >= 50:
            return f"{vs}: several gaps between narrative and on-chain reality."
        else:
            return f"{vs}: credibility score {sc:.0f} — narrative does not match data."
