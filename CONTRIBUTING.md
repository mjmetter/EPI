# Contributing to EPI

Thanks for considering a contribution. Bug reports, docs fixes, new data sources and new
metrics are all welcome. This project follows a [Code of Conduct](CODE_OF_CONDUCT.md).
Please report security problems privately, as described in [SECURITY.md](SECURITY.md).

## Before you start

- **Small fixes** (typos, docs, an obvious bug): open a pull request directly.
- **Bigger changes** (a new metric, a new data source, a change to scoring): open an
  issue first, so we can agree on the approach before you put in the work.
- Looking for a place to start? Try issues labelled
  [`good first issue`](https://github.com/mjmetter/EPI/labels/good%20first%20issue).

EPI has a few principles that decide what gets merged (see "Recommended use" in the
[README](README.md#recommended-use)):

- **Team level, not individuals.** Nothing ranks or shows named people by default.
- **Each metric stands on its own.** No composite score.
- **Bands only for outcomes.** Anything that is easy to inflate, or turns into a target
  once it has a band, is shown as unbanded context (`CONTEXT_METRICS`).

## Licence

EPI is licensed under the [MIT License](LICENSE). By submitting a contribution, you agree
that it is licensed under the same MIT License ("inbound = outbound"). You keep the
copyright to your work.

## Getting started

```bash
# Fork the repository on GitHub, then:
git clone https://github.com/<your-username>/EPI.git && cd EPI
make setup          # creates .venv and installs all dependencies
source .venv/bin/activate
make check          # lint + type check + tests, the same as CI
```

## Development loop

```bash
git checkout -b short-description-of-change
make format         # auto-fix formatting and import order
make check          # lint + type check + tests (same as CI)
git commit
git push origin short-description-of-change   # then open a pull request
```

## Code style

All enforced by CI, so you don't need to memorise rules:

- **120-character line limit** (ruff)
- **Double quotes** (ruff format)
- **Sorted imports** (ruff isort)
- **Type checking** (mypy, gentle config: no annotation requirements, but function bodies are checked)
- Run `make format` to fix most issues automatically

## Pull request expectations

- CI must be green (lint + type check + tests). `main` is protected: every change goes
  through a pull request with passing CI.
- Add tests for new logic.
- Keep changes focused: one concern per pull request.
- No new runtime dependencies without discussion. PyYAML and Jinja2 are the only ones,
  by design.
- Docs that describe the code (README, SCORING_DESIGN.md, `metrics_reference.csv`) stay
  in line with it.

## Adding a New Metric

The most common contribution. Follow these steps:

### 1. Collection

In `epi/collectors/git_metrics.py` (or `epi/collectors/repo_health.py` for health metrics, `epi/collectors/dora.py` for deployment and incident metrics):
- Add the metric collection logic
- Include it in the output JSON structure
- If it needs manual input, add it to `manual-input-template.yaml`

### 2. Scoring Bands

In `epi/scoring.py`:
- Add the metric to `METRIC_BANDS` (outcome metrics, with direction `higher` or `lower` is better and band thresholds) or to `CONTEXT_METRICS` (unbanded: shown with its trend, never scored). If a count or a style signal could become a target, it belongs in `CONTEXT_METRICS`.
- Read its value in `extract_metric_values`
- The scoring engine handles interpolation automatically
- Add a row to `metrics_reference.csv`; `tests/test_docs_consistency.py` checks it against the code

### 3. Display

In `epi/reports/productivity.py`:
- Add the metric to a category in `_ENGINEERING_METRIC_CATEGORIES`, with a label in `_METRIC_DISPLAY_LABELS` and a description in `_METRIC_DESCRIPTIONS`
- For custom display (suffix, formatting), update `_metric_value_str` in `epi/scoring.py`

### 4. Tests

- Add band scoring tests in `tests/test_scoring.py`
- Add collection tests if applicable in `tests/test_collect_health.py`
- Scoring and report tests use the synthetic data in `tests/fixtures/`

### 5. Verify

```bash
make check          # Lint, type check and all tests should pass
```

## Pre-commit Hooks (Optional)

If you want auto-formatting on every commit:

```bash
pre-commit install
```

This runs ruff check + format before each commit. CI remains the enforcement point — hooks are opt-in.

## Commands Reference

| Command | What It Does |
|---------|-------------|
| `make setup` | Create venv, install all deps |
| `make test` | Run pytest |
| `make test-cov` | Run tests with coverage |
| `make lint` | Check formatting + linting |
| `make format` | Auto-fix formatting |
| `make typecheck` | Run mypy |
| `make check` | All checks (lint + typecheck + test) |
| `make clean` | Remove caches and venv |
