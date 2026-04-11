<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=0,2,2,5,30&height=200&section=header&text=NikkAI&fontSize=72&fontColor=fff&animation=fadeIn&fontAlignY=38&desc=Don%27t%20trust.%20Verify.&descAlignY=60&descAlign=50" width="100%" />

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![CI](https://img.shields.io/github/actions/workflow/status/nikkaidev/NikkAI/ci.yml?style=flat-square&label=CI)](https://github.com/nikkaidev/NikkAI/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)
[![PyPI](https://img.shields.io/pypi/v/nikkai?style=flat-square)](https://pypi.org/project/nikkai/)

</div>

---

Every meme coin tells a story. Most of them are fiction.

NikkAI is named after 日記 — the Japanese word for *diary*. It reads a token's daily record and checks whether the story being told matches the data being written. Claims about LP locks, audits, and community governance are easy to make. NikkAI measures whether the on-chain evidence backs them up.

Built on four signals that can't be easily faked: claim verification, ownership distribution, signal decay, and narrative consistency over time.

---

## How It Works

```
On-chain Records (timestamped snapshots)
              │
              ▼
       ┌──────────────────────────────────┐
       │          NikkEngine              │
       │                                  │
       │  ┌────────────┐  ┌────────────┐ │
       │  │Claim Score │  │Concentrat. │ │
       │  │   (35%)    │  │   (25%)    │ │
       │  └────────────┘  └────────────┘ │
       │  ┌────────────┐  ┌────────────┐ │
       │  │Signal Decay│  │Consistency │ │
       │  │   (20%)    │  │   (20%)    │ │
       │  └────────────┘  └────────────┘ │
       │              │                  │
       │       Verified Score            │
       │          (0 – 100)              │
       └──────────────┬──────────────────┘
                      │
                      ▼
            Verify Status
    ✅ VERIFIED  →  85–100  →  Claims match reality
    🔍 CREDIBLE  →  70–84   →  Mostly consistent
    ⚠️  SUSPECT   →  50–69   →  Gaps detected
    🚩 FLAGGED   →  30–49   →  Significant discrepancies
    ❌ EXPOSED   →  0–29    →  Narrative disconnected from data
```

---

## Signals

### Claim Score (35%)

Pattern-detection against stated claims. Verifiable signals — LP locked, audited, renounced, burned tokens, open source code, doxxed team, DAO governance, vesting schedules — increase the score. Contradiction patterns — "100x guaranteed", "next SHIB", "insider alpha", "no rug safe" — penalize it. When `ANTHROPIC_API_KEY` is available, Claude Haiku adds semantic judgment blended at 55/45.

### Concentration (25%)

Uses the top-10 holder percentage as a Gini coefficient proxy. Tokens where 10 wallets control >70% of supply can be rugged with a single coordinated sell. Healthy distribution scores high. The threshold for "decentralized" is top-10 < 50%.

### Signal Decay (20%)

Measures the half-life of trading interest after price events. Organic tokens sustain volume across weeks. Pump-and-dumps collapse within 48–72 hours. Recovery events — volume drops then rebounds — are scored as positive signals of genuine demand.

### Narrative Consistency (20%)

Theme-vector cosine similarity across time windows. Projects that change their core narrative mid-flight are either pivoting from a failed thesis or preparing an exit. Stable, coherent messaging across observations scores high.

---

## Install

```bash
pip install nikkai
```

Or from source:

```bash
git clone https://github.com/nikkaidev/NikkAI.git
cd NikkAI
pip install -e ".[dev]"
```

---

## Usage

### CLI

```bash
# Verify a token (demo mode — no API key needed)
nikkai verify So11111111111111111111111111111111111111112 --demo

# With LLM claim analysis
ANTHROPIC_API_KEY=your_key nikkai verify <token_ca>

# Rank and compare multiple tokens
nikkai rank CA_1 CA_2 CA_3 CA_4 --top 3
```

**Example output:**
```
╭─ NikkAI — So111111111111... ──────────────────────╮
│  🔍 CREDIBLE                                       │
│  Verified Score: 73.8 / 100                        │
│  CREDIBLE: minor inconsistencies present but       │
│  overall story holds.                              │
╰────────────────────────────────────────────────────╯

 Metric          Score  Detail
 ──────────────────────────────────────────────────────
 Claim Score      81.2  Claims are largely backed by verifiable signals
 Concentration    68.4  top10=28.0% gini=0.25
 Signal Decay     71.3  half_life=42d recoveries=2
 Consistency      74.1  drift=0 coherence=0.89
```

### Python API

```python
from nikkai import NikkEngine, TokenRecord

engine = NikkEngine()  # set ANTHROPIC_API_KEY for LLM mode

records = [
    TokenRecord(
        token_ca="YourToken",
        timestamp=1704067200.0 + i * 86400,
        market_cap=500_000 + i * 8_000,
        holder_count=1200 + i * 18,
        volume_24h=75_000,
        price_usd=0.00042 + i * 0.000004,
        top10_holder_pct=0.28,
        age_days=60 + i,
        claims=["LP locked. Contract audited. Team doxxed."],
    )
    for i in range(10)
]

report = engine.verify("YourToken", records)

print(report.verify_status.value)  # "CREDIBLE"
print(report.verified_score)       # 73.8
print(report.is_trustworthy)       # True
print(report.llm_verdict)          # "CREDIBLE: minor inconsistencies..."
print(report.to_dict())            # full dict
```

### Batch / Ranking

```python
tokens = {"tokenA": records_a, "tokenB": records_b, "tokenC": records_c}

ranked = engine.rank(tokens)
for ca, report in ranked:
    print(f"{ca[:12]} | {report.verify_status.value:10} | {report.verified_score:.1f}")
```

---

## Docker

```bash
docker compose up

docker run --rm -e ANTHROPIC_API_KEY=$ANTHROPIC_API_KEY nikkai \
  verify <token_ca> --demo
```

---

## Development

```bash
pytest tests/ -v
pytest tests/ --cov=nikkai --cov-report=term-missing
ruff check nikkai/ cli/ tests/
```

---

## Why Credibility Over Price

| Signal | Price Action | Holder Count | NikkAI Verified Score |
|--------|-------------|--------------|----------------------|
| Gameable? | Yes | Yes (bots) | Harder |
| Detects false claims | No | No | Yes |
| Measures ownership risk | No | No | Yes |
| Tracks narrative drift | No | No | Yes |
| Works without API key | — | — | Yes |

Price is the last thing to know. Credibility is the first.

---

## Configuration

```env
# .env
ANTHROPIC_API_KEY=your_key   # optional — enables LLM claim analysis
SOLANA_RPC_URL=https://api.mainnet-beta.solana.com
LOG_LEVEL=INFO
CACHE_TTL=300
CACHE_MAX_SIZE=1000
```

---

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=30,5,2,2,0&height=120&section=footer" width="100%" />
