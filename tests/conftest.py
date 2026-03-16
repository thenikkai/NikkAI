import time
import pytest
from nikkai.models import TokenRecord

BASE_TS = 1704067200.0
DAY = 86400.0


def make_record(
    ca="testCA",
    days_offset=0,
    market_cap=500_000.0,
    holders=1000,
    volume=60_000.0,
    price=0.001,
    top10_pct=0.30,
    age_days=45.0,
    claims=None,
) -> TokenRecord:
    return TokenRecord(
        token_ca=ca,
        timestamp=BASE_TS + days_offset * DAY,
        market_cap=market_cap,
        holder_count=holders,
        volume_24h=volume,
        price_usd=price,
        top10_holder_pct=top10_pct,
        age_days=age_days,
        claims=claims or [],
    )


@pytest.fixture
def steady_records():
    return [
        make_record(days_offset=i, holders=1000 + i * 15, volume=60_000,
                    top10_pct=0.28, claims=["LP locked. Audited. Community driven."])
        for i in range(10)
    ]


@pytest.fixture
def whale_records():
    return [make_record(days_offset=i, top10_pct=0.85) for i in range(5)]


@pytest.fixture
def credible_claims():
    return [
        "LP locked 12 months. Contract audited by Rugcheck. Ownership renounced.",
        "DAO governance active. Tokens burned at launch. Open source on GitHub.",
        "Team doxxed. Vesting schedule: 24 months. Verified contract.",
    ]


@pytest.fixture
def fraudulent_claims():
    return [
        "100x guaranteed safe no rug!! Next SHIB insider alpha only here!!",
        "Whitelist exclusive 0% tax buy sell — last chance before moon!!",
        "Next DOGE guaranteed safu insider call 1000x don't miss!!",
    ]
