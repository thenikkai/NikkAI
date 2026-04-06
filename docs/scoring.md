# NikkAI Scoring Methodology

## Verified Score

```
verified_score = (claim_score × 0.35) + (concentration × 0.25) + (decay × 0.20) + (consistency × 0.20)
```

### Weight rationale

- **Claim Score (35%)** — The heaviest weight because narrative manipulation is the primary attack vector. A token that makes false claims is more dangerous than one with concentrated ownership.
- **Concentration (25%)** — Whale dominance is the most predictable rug vector. Top-10 holding >70% means coordinated exit is trivially easy.
- **Signal Decay (20%)** — Organic interest sustains over weeks. Artificial pumps collapse within days.
- **Consistency (20%)** — Projects that suddenly change their stated purpose are either pivoting from failure or preparing an exit.

## Metrics

### Claim Score

Cross-references stated claims against verifiable patterns:

```
score = (verified_claims / total_signals) × 100 - (contradictions × 8)
```

Verified patterns: LP locked, audited, renounced, burned, open source, doxxed, DAO, vesting
Contradiction patterns: guaranteed, no rug safe, next SHIB/DOGE, insider alpha, whitelist exclusive

### Concentration

Uses top-10 holder percentage as a Gini proxy:

```
gini ≈ top10_pct × 0.9
score: top10 ≤ 20% → 90+, ≤ 40% → 70–90, ≤ 60% → 40–70, > 60% → 0–40
```

### Signal Decay

Measures how fast trading interest decays after price events:

```
half_life_days = days until volume reaches 50% of peak
score: 90+ days → 100, 30 days → 60, 7 days → 20
```

Recovery events and sustained volume add bonuses.

### Narrative Consistency

Theme-vector cosine similarity across time windows:

```
coherence_rate = avg(cosine_similarity(vector_i, vector_{i+1}))
drift_events = count(similarity < 0.3)
```
