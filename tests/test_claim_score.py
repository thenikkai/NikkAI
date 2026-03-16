import pytest
from tests.conftest import make_record
from nikkai.analyzers.claim_score import analyze_claim_score


class TestClaimScore:
    def test_empty_records_neutral(self):
        r = analyze_claim_score([])
        assert r.score == 50.0

    def test_no_claims_neutral(self):
        r = analyze_claim_score([make_record()])
        assert r.score == 50.0

    def test_credible_claims_score_high(self, credible_claims):
        recs = [make_record(claims=[c]) for c in credible_claims]
        r = analyze_claim_score(recs)
        assert r.score > 50

    def test_fraudulent_claims_score_low(self, fraudulent_claims):
        recs = [make_record(claims=[c]) for c in fraudulent_claims]
        r = analyze_claim_score(recs)
        assert r.score < 50

    def test_credible_beats_fraudulent(self, credible_claims, fraudulent_claims):
        cred_recs = [make_record(claims=[c]) for c in credible_claims]
        fraud_recs = [make_record(claims=[c]) for c in fraudulent_claims]
        assert analyze_claim_score(cred_recs).score > analyze_claim_score(fraud_recs).score

    def test_verified_count_positive_for_credible(self, credible_claims):
        recs = [make_record(claims=[c]) for c in credible_claims]
        r = analyze_claim_score(recs)
        assert r.verified_claims > 0

    def test_contradiction_count_for_fraud(self, fraudulent_claims):
        recs = [make_record(claims=[c]) for c in fraudulent_claims]
        r = analyze_claim_score(recs)
        assert r.contradiction_count > 0

    def test_score_bounds(self, credible_claims, fraudulent_claims):
        for claims in [credible_claims, fraudulent_claims, []]:
            recs = [make_record(claims=[c]) for c in claims] if claims else [make_record()]
            r = analyze_claim_score(recs)
            assert 0 <= r.score <= 100

    def test_summary_not_empty(self, credible_claims):
        recs = [make_record(claims=[c]) for c in credible_claims]
        r = analyze_claim_score(recs)
        assert len(r.summary) > 0

    def test_lp_locked_is_verified(self):
        recs = [make_record(claims=["LP locked 6 months verified contract"])]
        r = analyze_claim_score(recs)
        assert r.verified_claims > 0
