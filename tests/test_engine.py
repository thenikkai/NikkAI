import pytest
from tests.conftest import make_record
from nikkai.engine import NikkEngine
from nikkai.models import VerifiedReport, VerifyStatus


@pytest.fixture
def engine():
    return NikkEngine(api_key=None)


@pytest.fixture
def credible_records():
    return [
        make_record(
            days_offset=i,
            holders=1500 + i * 20,
            volume=80_000,
            top10_pct=0.22,
            age_days=60 + i,
            claims=["LP locked 12 months. Audited. Team doxxed. DAO governance. Tokens burned."],
        )
        for i in range(10)
    ]


@pytest.fixture
def exposed_records():
    return [
        make_record(
            days_offset=i,
            holders=200,
            volume=5_000,
            top10_pct=0.88,
            age_days=2,
            claims=["100x guaranteed safe no rug next SHIB insider alpha!!"],
        )
        for i in range(4)
    ]


class TestNikkEngine:
    def test_verify_returns_report(self, engine, credible_records):
        r = engine.verify("credCA", credible_records)
        assert isinstance(r, VerifiedReport)

    def test_score_in_range(self, engine, credible_records):
        r = engine.verify("credCA2", credible_records)
        assert 0 <= r.verified_score <= 100

    def test_has_verify_status(self, engine, credible_records):
        r = engine.verify("credCA3", credible_records)
        assert isinstance(r.verify_status, VerifyStatus)

    def test_raises_on_empty_records(self, engine):
        with pytest.raises(ValueError):
            engine.verify("empty", [])

    def test_cache_returns_same_result(self, engine, credible_records):
        r1 = engine.verify("cache_tk", credible_records)
        r2 = engine.verify("cache_tk", credible_records)
        assert r1.verified_score == r2.verified_score

    def test_credible_beats_exposed(self, engine, credible_records, exposed_records):
        r_cred = engine.verify("cred_tk", credible_records)
        r_exp = engine.verify("exp_tk", exposed_records)
        assert r_cred.verified_score > r_exp.verified_score

    def test_exposed_is_not_trustworthy(self, engine, exposed_records):
        r = engine.verify("exp_tk2", exposed_records)
        assert r.is_trustworthy is False

    def test_batch_verify_all_returned(self, engine, credible_records, exposed_records):
        results = engine.batch_verify({"cred": credible_records, "exp": exposed_records})
        assert len(results) == 2
        assert "cred" in results and "exp" in results

    def test_rank_sorted_descending(self, engine, credible_records, exposed_records):
        ranked = engine.rank({"cred": credible_records, "exp": exposed_records})
        scores = [r.verified_score for _, r in ranked]
        assert scores == sorted(scores, reverse=True)

    def test_report_has_verdict(self, engine, credible_records):
        r = engine.verify("verdict_tk", credible_records)
        assert len(r.llm_verdict) > 0

    def test_to_dict_complete(self, engine, credible_records):
        r = engine.verify("dict_tk", credible_records)
        d = r.to_dict()
        assert d["token_ca"] == "dict_tk"
        assert d["verify_status"] in [s.value for s in VerifyStatus]
