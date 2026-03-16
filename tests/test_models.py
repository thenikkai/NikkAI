import pytest
from nikkai.models import (
    TokenRecord,
    VerifyStatus,
    VerifiedReport,
    ClaimScoreResult,
    ConcentrationResult,
    DecayResult,
    ConsistencyResult,
    classify_verify,
)


class TestTokenRecord:
    def test_valid_record(self):
        r = TokenRecord("CA", 1000.0, 500_000, 1000, 60_000, 0.001, 0.30, 45.0)
        assert r.token_ca == "CA"

    def test_rejects_negative_market_cap(self):
        with pytest.raises(ValueError):
            TokenRecord("CA", 1000.0, -1, 1000, 60_000, 0.001)

    def test_rejects_negative_holders(self):
        with pytest.raises(ValueError):
            TokenRecord("CA", 1000.0, 500_000, -5, 60_000, 0.001)

    def test_rejects_invalid_top10_pct_high(self):
        with pytest.raises(ValueError):
            TokenRecord("CA", 1000.0, 500_000, 1000, 60_000, 0.001, top10_holder_pct=1.5)

    def test_rejects_invalid_top10_pct_low(self):
        with pytest.raises(ValueError):
            TokenRecord("CA", 1000.0, 500_000, 1000, 60_000, 0.001, top10_holder_pct=-0.1)

    def test_rejects_negative_age(self):
        with pytest.raises(ValueError):
            TokenRecord("CA", 1000.0, 500_000, 1000, 60_000, 0.001, age_days=-1)

    def test_boundary_top10_pct_zero(self):
        r = TokenRecord("CA", 1000.0, 500_000, 1000, 60_000, 0.001, top10_holder_pct=0.0)
        assert r.top10_holder_pct == 0.0

    def test_boundary_top10_pct_one(self):
        r = TokenRecord("CA", 1000.0, 500_000, 1000, 60_000, 0.001, top10_holder_pct=1.0)
        assert r.top10_holder_pct == 1.0

    def test_claims_default_empty(self):
        r = TokenRecord("CA", 1000.0, 500_000, 1000, 60_000, 0.001)
        assert r.claims == []


class TestClassifyVerify:
    def test_verified_at_100(self):
        assert classify_verify(100) == VerifyStatus.VERIFIED

    def test_verified_at_85(self):
        assert classify_verify(85) == VerifyStatus.VERIFIED

    def test_credible_at_70(self):
        assert classify_verify(70) == VerifyStatus.CREDIBLE

    def test_credible_at_84(self):
        assert classify_verify(84.9) == VerifyStatus.CREDIBLE

    def test_suspect_at_50(self):
        assert classify_verify(50) == VerifyStatus.SUSPECT

    def test_suspect_at_69(self):
        assert classify_verify(69) == VerifyStatus.SUSPECT

    def test_flagged_at_30(self):
        assert classify_verify(30) == VerifyStatus.FLAGGED

    def test_flagged_at_49(self):
        assert classify_verify(49) == VerifyStatus.FLAGGED

    def test_exposed_at_0(self):
        assert classify_verify(0) == VerifyStatus.EXPOSED

    def test_exposed_at_29(self):
        assert classify_verify(29) == VerifyStatus.EXPOSED

    def test_five_levels_reachable(self):
        classes = {classify_verify(s) for s in [10, 35, 55, 75, 90]}
        assert len(classes) == 5


class TestVerifiedReport:
    def _make_report(self, score: float) -> VerifiedReport:
        return VerifiedReport(
            token_ca="TK",
            verified_score=score,
            verify_status=classify_verify(score),
            claim_score=ClaimScoreResult(score=score, verified_claims=3, unverified_claims=1, contradiction_count=0),
            concentration=ConcentrationResult(score=score, gini_coefficient=0.3, top10_avg_pct=0.30, is_decentralized=True),
            decay=DecayResult(score=score, half_life_days=30.0, recovery_count=1, sustained_interest=True),
            consistency=ConsistencyResult(score=score, drift_events=0, coherence_rate=0.9, message_stability=True),
        )

    def test_trustworthy_verified(self):
        assert self._make_report(90).is_trustworthy is True

    def test_trustworthy_credible(self):
        assert self._make_report(75).is_trustworthy is True

    def test_not_trustworthy_suspect(self):
        assert self._make_report(55).is_trustworthy is False

    def test_not_trustworthy_exposed(self):
        assert self._make_report(15).is_trustworthy is False

    def test_to_dict_keys(self):
        d = self._make_report(72).to_dict()
        assert all(k in d for k in ["token_ca", "verified_score", "verify_status", "breakdown", "is_trustworthy"])

    def test_to_dict_breakdown_keys(self):
        bd = self._make_report(72).to_dict()["breakdown"]
        assert all(k in bd for k in ["claim_score", "concentration", "decay", "consistency"])
