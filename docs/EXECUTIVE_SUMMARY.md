# Executive Summary — Cross-Domain Analytics Portfolio

All metrics below are computed deterministically by `scripts/run_audits.py` from the repository's raw CSV datasets.

| Service Line | Project | Dataset Scale | Headline Quantitative Finding |
|---|---|---|---|
| Deals / PE & VC Advisory | **Venture Finance India** | 3,044 deals | Top 3 hubs capture **74.4%** of $38.07B disclosed capital; **32.1%** lack disclosed ticket size. |
| Customer & Growth Strategy | **Consumer Value Analytics** | 12,575 POS rows | Cleaning retains **95.2%** of records; top RFM segment drives **25.5%** of clean revenue. |
| Macro & Public Policy | **Macro Health Resilience** | 350,085 rows (255 regions) | India 7-day average cases peaked at **391,280** (2021-05-09), leading peak deaths by **15 days**. |
| Financial Risk & Credit Modeling | **Risk Survival Modeling** | 120,000 audit sample | `HistGradientBoosting` reaches **ROC-AUC 0.940**, **KS 0.732**, **Brier 0.090** vs. Logistic ROC-AUC 0.859. |
| Operations & Benchmarking | **Sports Operations Analytics** | 950 IPL matches | Toss winners win **51.69%** of matches; **Chennai Super Kings** leads win share (**58.2%**). |

## Generated Visuals (`reports/figures/`)
- `venture_city_concentration.png`
- `consumer_rfm_segments.png`
- `macro_india_surge_lag.png`
- `risk_model_scorecard.png`
- `sports_franchise_win_share.png`

## Reproducibility
```bash
pip install -r requirements-dev.txt
PYTHONPATH=src python scripts/run_audits.py
pytest -q
```
