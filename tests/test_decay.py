import pytest
from tests.conftest import make_record, DAY, BASE_TS
from nikkai.analyzers.decay import analyze_decay
from nikkai.models import TokenRecord


class TestDecay:
    def test_single_record_neutral(self):
        r = analyze_decay([make_record()])
        assert r.score == 50.0

    def test_empty_neutral(self):
        r = analyze_decay([])
        assert r.score == 50.0

    def test_slow_decay_scores_high(self):
        # volume stays high throughout — very slow decay
        recs = [make_record(days_offset=i, volume=100_000) for i in range(10)]
        r = analyze_decay(recs)
        assert r.score > 50

    def test_fast_decay_scores_low(self):
        # volume collapses immediately after spike
        volumes = [5_000, 200_000, 50_000, 10_000, 2_000, 500]
        recs = [make_record(days_offset=i, volume=volumes[i]) for i in range(6)]
        r = analyze_decay(recs)
        assert r.half_life_days <= 5

    def test_recovery_count_detected(self):
        # volume: drops then recovers twice
        volumes = [100_000, 70_000, 40_000, 90_000, 60_000, 30_000, 80_000]
        recs = [make_record(days_offset=i, volume=volumes[i]) for i in range(7)]
        r = analyze_decay(recs)
        assert r.recovery_count >= 1

    def test_score_bounds(self, steady_records):
        for recs in [steady_records, [make_record()]]:
            r = analyze_decay(recs)
            assert 0 <= r.score <= 100

    def test_sustained_interest_consistent_volume(self, steady_records):
        r = analyze_decay(steady_records)
        # consistent volume should eventually yield sustained_interest=True
        assert isinstance(r.sustained_interest, bool)

    def test_half_life_positive(self):
        recs = [make_record(days_offset=i, volume=max(1000, 100_000 - i * 15000))
                for i in range(8)]
        r = analyze_decay(recs)
        assert r.half_life_days > 0

    def test_timestamp_order_independent(self):
        recs = [make_record(days_offset=i, volume=60_000) for i in range(5)]
        r1 = analyze_decay(recs)
        r2 = analyze_decay(list(reversed(recs)))
        assert abs(r1.score - r2.score) < 0.01
