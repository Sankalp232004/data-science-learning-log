# Portfolio Map

Crosswalk linking each analytical engagement to target advisory service lines, datasets, notebooks, and verified artifacts.

| Service Line | Project | Core Question | Verified Assets |
|---|---|---|---|
| Deals / PE & VC Advisory | [Venture Finance India](../projects/venture_finance_india) | Where is Indian venture capital concentrated, and how incomplete is disclosed deal reporting? | `notebooks/venture_finance_pipeline.ipynb`, `reports/figures/venture_city_concentration.png` |
| Customer & Growth Strategy | [Consumer Value Analytics](../projects/consumer_value_analytics) | How do you audit noisy POS logs and segment customers for retention ROI? | `notebooks/retail_data_cleaning.ipynb`, `notebooks/customer_segmentation.ipynb`, `reports/figures/consumer_rfm_segments.png` |
| Macro & Public Policy | [Macro Health Resilience](../projects/macro_health_resilience) | How long do confirmed case surges lead mortality peaks for hospital capacity sequencing? | `notebooks/macro_health_resilience.ipynb`, `reports/figures/macro_india_surge_lag.png` |
| Financial Risk & Credit Modeling | [Risk Survival Modeling](../projects/risk_survival_modeling) | How do interpretable baselines compare against boosted trees on ROC-AUC, KS, and Brier score? | `notebooks/data_inspection.ipynb`, `notebooks/survival_model.ipynb`, `reports/figures/risk_model_scorecard.png` |
| Operations & Benchmarking | [Sports Operations Analytics](../projects/sports_operations_analytics) | How do franchise win shares and toss advantages compare across 15 seasons? | `notebooks/ipl_data_pipeline.ipynb`, `reports/figures/sports_franchise_win_share.png` |

## Shared Tooling

- **`src/portfolio_kit/validation.py`** — Data contract audits (`profile_contract`)
- **`src/portfolio_kit/cleaning.py`** — `normalize_columns`, `canonicalize_indian_city`, `parse_currency_usd`
- **`src/portfolio_kit/analytics.py`** — `compute_binary_scorecard` (ROC-AUC, PR-AUC, Brier, KS), `compute_rfm_table`, `compute_rolling_growth`
- **`scripts/run_audits.py`** — Regenerates [EXECUTIVE_SUMMARY.md](EXECUTIVE_SUMMARY.md), `reports/portfolio_metrics.json`, and all 5 figures deterministically
