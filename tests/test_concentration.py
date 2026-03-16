import pytest
from tests.conftest import make_record
from nikkai.analyzers.concentration import analyze_concentration


class TestConcentration:
    def test_empty_returns_zero_score(self):
        r = analyze_concentration([])
        assert r.score == 0.0

    def test_no_concentration_data_neutral(self):
        recs = [make_record(top10_pct=0.0)]
        r = analyze_concentration(recs)
        assert r.score == 50.0

    def test_low_concentration_scores_high(self):
        recs = [make_record(top10_pct=0.15) for _ in range(5)]
        r = analyze_concentration(recs)
        assert r.score > 70

    def test_high_concentration_scores_low(self, whale_records):
        r = analyze_concentration(whale_records)
        assert r.score < 40

    def test_well_distributed_is_decentralized(self):
        recs = [make_record(top10_pct=0.25) for _ in range(5)]
        r = analyze_concentration(recs)
        assert r.is_decentralized is True

    def test_whale_dominated_not_decentralized(self, whale_records):
        r = analyze_concentration(whale_records)
        assert r.is_decentralized is False

    def test_score_bounds(self, whale_records, steady_records):
        for recs in [whale_records, steady_records, []]:
            r = analyze_concentration(recs)
            assert 0 <= r.score <= 100

    def test_gini_range(self):
        recs = [make_record(top10_pct=0.40) for _ in range(5)]
        r = analyze_concentration(recs)
        assert 0 <= r.gini_coefficient <= 1

    def test_lower_concentration_better_score(self):
        low = analyze_concentration([make_record(top10_pct=0.10)])
        high = analyze_concentration([make_record(top10_pct=0.80)])
        assert low.score > high.score

    def test_top10_avg_matches_input(self):
        recs = [make_record(top10_pct=0.40) for _ in range(3)]
        r = analyze_concentration(recs)
        assert abs(r.top10_avg_pct - 0.40) < 0.01
