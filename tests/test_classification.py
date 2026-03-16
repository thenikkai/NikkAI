import pytest
from nikkai.models import VerifyStatus, classify_verify


class TestVerifyClassification:
    @pytest.mark.parametrize("score,expected", [
        (100,   VerifyStatus.VERIFIED),
        (92,    VerifyStatus.VERIFIED),
        (85,    VerifyStatus.VERIFIED),
        (84.9,  VerifyStatus.CREDIBLE),
        (77,    VerifyStatus.CREDIBLE),
        (70,    VerifyStatus.CREDIBLE),
        (69.9,  VerifyStatus.SUSPECT),
        (60,    VerifyStatus.SUSPECT),
        (50,    VerifyStatus.SUSPECT),
        (49.9,  VerifyStatus.FLAGGED),
        (40,    VerifyStatus.FLAGGED),
        (30,    VerifyStatus.FLAGGED),
        (29.9,  VerifyStatus.EXPOSED),
        (15,    VerifyStatus.EXPOSED),
        (0,     VerifyStatus.EXPOSED),
    ])
    def test_boundary_values(self, score, expected):
        assert classify_verify(score) == expected

    def test_status_values(self):
        assert VerifyStatus.VERIFIED.value == "VERIFIED"
        assert VerifyStatus.EXPOSED.value == "EXPOSED"

    def test_ordering_consistent(self):
        scores = [10, 35, 55, 75, 90]
        classes = [classify_verify(s) for s in scores]
        expected = [VerifyStatus.EXPOSED, VerifyStatus.FLAGGED, VerifyStatus.SUSPECT,
                    VerifyStatus.CREDIBLE, VerifyStatus.VERIFIED]
        assert classes == expected
