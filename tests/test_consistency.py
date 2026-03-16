import pytest
from tests.conftest import make_record
from nikkai.analyzers.consistency import analyze_consistency


class TestConsistency:
    def test_empty_records_default(self):
        r = analyze_consistency([])
        assert r.score == 60.0

    def test_single_record_default(self):
        r = analyze_consistency([make_record(claims=["LP locked. DAO."])])
        assert r.score == 60.0

    def test_consistent_theme_no_drift(self):
        # all records talk about same theme (meme/community)
        recs = [
            make_record(days_offset=i, claims=["Community driven meme culture forever"])
            for i in range(5)
        ]
        r = analyze_consistency(recs)
        assert r.drift_events == 0

    def test_drifting_theme_detected(self):
        # theme switches between different domains each record
        themes = [
            ["defi yield staking protocol"],
            ["nft collectible pfp gaming"],
            ["payments merchant commerce"],
            ["ai machine learning llm"],
            ["privacy anon stealth"],
        ]
        recs = [make_record(days_offset=i, claims=themes[i]) for i in range(5)]
        r = analyze_consistency(recs)
        assert r.drift_events >= 1

    def test_no_claims_consistent_by_default(self):
        recs = [make_record() for _ in range(5)]
        r = analyze_consistency(recs)
        assert r.coherence_rate >= 0.5

    def test_score_bounds(self, steady_records):
        r = analyze_consistency(steady_records)
        assert 0 <= r.score <= 100

    def test_coherence_rate_range(self):
        recs = [make_record(days_offset=i, claims=["DAO governance community"]) for i in range(4)]
        r = analyze_consistency(recs)
        assert 0 <= r.coherence_rate <= 1

    def test_consistent_message_stability(self):
        recs = [make_record(days_offset=i, claims=["LP locked DAO community meme"])
                for i in range(5)]
        r = analyze_consistency(recs)
        assert isinstance(r.message_stability, bool)

    def test_stable_message_reduces_drift(self):
        stable_recs = [make_record(days_offset=i, claims=["meme community culture dao"])
                       for i in range(6)]
        r = analyze_consistency(stable_recs)
        assert r.drift_events < 3
