# Contributing to NikkAI

We welcome contributors who care about data integrity in crypto markets.

## Setup

```bash
git clone https://github.com/nikkaidev/NikkAI.git
cd NikkAI
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -e ".[dev]"
```

## Tests

```bash
pytest tests/ -v
pytest tests/ --cov=nikkai --cov-report=term-missing
```

## Linting

```bash
ruff check nikkai/ cli/ tests/
```

## Contributing a New Signal

1. Add analyzer to `nikkai/analyzers/`
2. Update `NikkEngine._WEIGHTS` with new metric
3. Add tests (minimum 8 per analyzer)
4. Update `docs/`

## PR Process

1. Fork → feature branch → PR against `main`
2. Tests must pass, coverage must not drop below 70%

## Contributors

- **nikkaidev** — project founder
- **lex-crypto** — credibility signal design
- **p3tra** — decay and concentration models
- **0xhane** — LLM agent integration

Co-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>
