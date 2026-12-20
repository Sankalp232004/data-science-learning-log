# Economics & Finance Analytics Portfolio

Cross-domain analytics monorepo covering macroeconomics, venture finance, consumer lifecycle value, credit-style risk modeling, and operations benchmarking — backed by a shared Python package (`src/portfolio_kit/`), automated data-contract audits, consulting-grade figures, and CI checks.

![CI](https://img.shields.io/badge/CI-pytest%20%2B%20ruff-0ea5e9)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab)

## Portfolio at a Glance

See [docs/EXECUTIVE_SUMMARY.md](docs/EXECUTIVE_SUMMARY.md) for the latest verified output table produced directly from the raw CSVs by `scripts/run_audits.py`.

| Advisory Service Line | Project | Dataset Scale | Verified Headline Finding |
|---|---|---|---|
| Deals / PE & VC Advisory | [Venture Finance India](projects/venture_finance_india) | 3,044 deals | Top 3 hubs capture **74.4%** of **$38.07B** disclosed capital; **32.1%** undisclosed ticket size |
| Customer & Growth Strategy | [Consumer Value Analytics](projects/consumer_value_analytics) | 12,575 POS rows | Cleaning retains **95.2%**; top RFM cluster drives **25.5%** of clean revenue |
| Macro & Public Policy | [Macro Health Resilience](projects/macro_health_resilience) | 350,085 rows (255 regions) | India 7-day avg cases peaked at **391,280** (`2021-05-09`), leading deaths by **15 days** |
| Financial Risk & Credit Modeling | [Risk Survival Modeling](projects/risk_survival_modeling) | 120,000 audit sample | `HistGradientBoosting`: **ROC-AUC 0.940**, **KS 0.732**, **Brier 0.090** vs. Logistic **0.859** |
| Operations & Benchmarking | [Sports Operations Analytics](projects/sports_operations_analytics) | 950 IPL matches | Toss winners win **51.69%**; **Chennai Super Kings** leads win share (**58.2%**) |

![Indian Venture Funding Concentration](reports/figures/venture_city_concentration.png)

## Repository Architecture

```text
docs/
├── EXECUTIVE_SUMMARY.md         # Auto-generated quantitative summary across all 5 datasets
└── PORTFOLIO_MAP.md             # Role & service-line crosswalk
projects/
├── venture_finance_india/       # Deal tracking, canonical hub mapping, ticket-size hygiene
├── consumer_value_analytics/    # POS remediation, RFM & K-Means customer segmentation
├── macro_health_resilience/     # OWID time-series diagnostics & surge-to-mortality lag
├── risk_survival_modeling/      # Credit-risk style binary scorecard (ROC/PR/KS/Brier)
└── sports_operations_analytics/ # Win-share benchmarking & toss-effect evaluation
src/portfolio_kit/
├── validation.py                # Schema contract checks, null & duplicate profiling
├── cleaning.py                  # Column normalization, Indian city aliases, USD parsing
├── analytics.py                 # Binary risk scorecard (KS/Brier), RFM table, rolling growth
└── plotting.py                  # Unified matplotlib/seaborn theme
scripts/run_audits.py            # Reproducible audit & figure generator
reports/
├── portfolio_metrics.json       # Machine-readable verified metrics
└── figures/                     # 5 consulting-grade charts
tests/test_portfolio_kit.py      # Deterministic unit tests for CI
```

## Quickstart

```bash
pip install -r requirements-dev.txt
ruff check src tests scripts
pytest -q
PYTHONPATH=src python scripts/run_audits.py
```

## Design Standards

- **Shared, testable utilities:** Reusable validation, cleaning, and evaluation code lives in `src/portfolio_kit/` instead of being duplicated across notebooks.
- **Data-contract discipline:** Every dataset is audited for missingness, duplicate rows, and schema conformance before modeling.
- **Fast CI:** Unit tests validate `portfolio_kit` without needing to load the ~180 MB of raw CSV extracts on every runner.
