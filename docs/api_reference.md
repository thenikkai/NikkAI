# NikkAI API Reference

## NikkEngine

```python
from nikkai import NikkEngine

engine = NikkEngine(api_key=None)  # ANTHROPIC_API_KEY env var as fallback
```

### `verify(token_ca, records) -> VerifiedReport`

```python
from nikkai import NikkEngine, TokenRecord

engine = NikkEngine()
records = [
    TokenRecord(
        token_ca="So111...",
        timestamp=1704067200.0,
        market_cap=500_000,
        holder_count=1200,
        volume_24h=75_000,
        price_usd=0.00042,
        top10_holder_pct=0.28,
        age_days=60,
        claims=["LP locked. Audited. Team doxxed."],
    )
]
report = engine.verify("So111...", records)
print(report.verify_status.value)  # "CREDIBLE"
print(report.verified_score)       # 72.4
```

### `batch_verify(tokens) -> dict[str, VerifiedReport]`

```python
results = engine.batch_verify({"tkA": records_a, "tkB": records_b})
```

### `rank(tokens) -> list[tuple[str, VerifiedReport]]`

```python
ranked = engine.rank({"tkA": records_a, "tkB": records_b})
for ca, report in ranked:
    print(f"{ca}: {report.verified_score:.1f} ({report.verify_status.value})")
```

## TokenRecord

```python
TokenRecord(
    token_ca: str,
    timestamp: float,
    market_cap: float,
    holder_count: int,
    volume_24h: float,
    price_usd: float,
    top10_holder_pct: float = 0.0,  # 0.0–1.0
    age_days: float = 0.0,
    claims: list[str] = [],          # social text / stated narrative
)
```

## VerifyStatus

```python
VerifyStatus.VERIFIED   # 85-100
VerifyStatus.CREDIBLE   # 70-84
VerifyStatus.SUSPECT    # 50-69
VerifyStatus.FLAGGED    # 30-49
VerifyStatus.EXPOSED    # 0-29
```

## VerifiedReport

```python
report.verified_score        # float
report.verify_status         # VerifyStatus
report.is_trustworthy        # bool (VERIFIED or CREDIBLE)
report.llm_verdict           # str
report.to_dict()             # JSON-serializable dict
```
