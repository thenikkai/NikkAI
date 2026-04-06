# Changelog

## [0.2.1] - 2026-04-15
### Fixed
- ClaimAgent fallback handles empty JSON from LLM gracefully
- Decay analyzer: zero-volume records no longer skew half-life calculation

## [0.2.0] - 2026-04-08
### Added
- Verify Status classification: VERIFIED → CREDIBLE → SUSPECT → FLAGGED → EXPOSED
- `rank` CLI command for batch token comparison
- Docker and docker-compose support
- VerdictAgent for single-sentence LLM credibility verdicts

### Changed
- Rebalanced engine weights: claim_score 35%, concentration 25%, decay 20%, consistency 20%

## [0.1.1] - 2026-03-22
### Added
- ClaimAgent with LLM + heuristic blend (55/45)
- `nikkai verify` CLI with Rich panel output
- Concentration analyzer using top-10 holder proxy

### Fixed
- Consistency analyzer: single-record edge case now returns neutral score

## [0.1.0] - 2026-02-28
### Added
- Initial release
- Core metrics: claim_score, concentration, signal decay, narrative consistency
- 55+ tests across all analyzers and engine
- CI matrix Python 3.10/3.11/3.12
