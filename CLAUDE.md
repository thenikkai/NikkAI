# NikkAI — Project Context

## What is this

Credibility verification engine for Solana meme coin narratives.

Signals: claim verification, holder concentration (Gini), signal decay half-life, narrative consistency.

Output: Verified Score (0-100) + Verify Status (VERIFIED → EXPOSED).

## Stack

- Python 3.10+, typer + rich CLI
- Claude Haiku via Anthropic SDK (optional, heuristic fallback always works)
- Docker

## GitHub Account

- Owner: `nikkaidev` (dedicated)

## Tests

```bash
pytest tests/ -v
```
