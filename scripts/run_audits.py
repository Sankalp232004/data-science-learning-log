"""Run fast, reproducible data-contract audits and executive modeling across all 5 portfolio projects."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from portfolio_kit.analytics import compute_binary_scorecard, compute_rfm_table  # noqa: E402
from portfolio_kit.cleaning import (  # noqa: E402
    canonicalize_indian_city,
    normalize_columns,
    parse_currency_usd,
)
from portfolio_kit.plotting import apply_executive_theme  # noqa: E402
from portfolio_kit.validation import profile_contract  # noqa: E402

FIG_DIR = ROOT / "reports" / "figures"
METRICS_PATH = ROOT / "reports" / "portfolio_metrics.json"
SUMMARY_PATH = ROOT / "docs" / "EXECUTIVE_SUMMARY.md"


def audit_venture_finance() -> dict[str, Any]:
    path = ROOT / "projects" / "venture_finance_india" / "data" / "startup_funding.csv"
    raw = pd.read_csv(path, encoding="utf-8", low_memory=False)
    df = normalize_columns(raw)
    contract = profile_contract(raw, "startup_funding.csv")

    city_col = next(c for c in df.columns if "city" in c)
    amt_col = next(c for c in df.columns if "amount" in c)
    ind_col = next(c for c in df.columns if "industry" in c)

    df["city_clean"] = df[city_col].map(canonicalize_indian_city)
    df["amount_usd"] = df[amt_col].map(parse_currency_usd)
    disclosed = df.dropna(subset=["amount_usd"]).copy()

    missing_amt_pct = round(float(df["amount_usd"].isna().mean() * 100.0), 1)
    top_cities = (
        disclosed.groupby("city_clean")["amount_usd"]
        .agg(deals="count", total_usd="sum", median_usd="median")
        .sort_values("total_usd", ascending=False)
        .head(8)
    )
    top3_share = round(float(top_cities.head(3)["total_usd"].sum() / disclosed["amount_usd"].sum() * 100.0), 1)

    apply_executive_theme()
    fig, ax = plt.subplots(figsize=(9.5, 4.9))
    plot_df = top_cities.reset_index()
    sns.barplot(data=plot_df, x="total_usd", y="city_clean", color="#0f4c81", ax=ax)
    ax.set_title("Indian Venture Funding Concentration by Canonical Hub (Disclosed USD)")
    ax.set_xlabel("Total Disclosed Funding (USD Billions)")
    ax.set_ylabel("")
    ax.set_xticks(ax.get_xticks())
    ax.set_xticklabels([f"${x / 1e9:.1f}B" for x in ax.get_xticks()])
    fig.tight_layout()
    fig.savefig(FIG_DIR / "venture_city_concentration.png")
    plt.close(fig)

    top_sectors = (
        df[ind_col].fillna("Unspecified").astype(str).str.strip().replace("", "Unspecified").value_counts().head(5)
    )
    return {
        "contract": contract.to_dict(),
        "total_deals": int(len(df)),
        "disclosed_deals": int(len(disclosed)),
        "undisclosed_amount_pct": missing_amt_pct,
        "total_disclosed_usd_billions": round(float(disclosed["amount_usd"].sum() / 1e9), 2),
        "median_ticket_usd_millions": round(float(disclosed["amount_usd"].median() / 1e6), 2),
        "top_3_hub_capital_share_pct": top3_share,
        "top_hubs": [
            {
                "city": idx,
                "deals": int(row["deals"]),
                "total_usd_millions": round(float(row["total_usd"] / 1e6), 1),
            }
            for idx, row in top_cities.head(5).iterrows()
        ],
        "top_sectors_by_deal_count": {str(k): int(v) for k, v in top_sectors.items()},
    }


def audit_consumer_value() -> dict[str, Any]:
    path = ROOT / "projects" / "consumer_value_analytics" / "data" / "dirty_retail_sales.csv"
    raw = pd.read_csv(path, low_memory=False)
    contract = profile_contract(raw, "dirty_retail_sales.csv")
    df = normalize_columns(raw)

    df["price_per_unit"] = pd.to_numeric(df["price_per_unit"], errors="coerce")
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["total_spent"] = pd.to_numeric(df["total_spent"], errors="coerce")
    df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce")

    clean = df.dropna(subset=["customer_id", "transaction_date", "total_spent"]).copy()
    clean = clean[(clean["total_spent"] > 0) & (clean["quantity"].fillna(1) > 0)]
    retention_pct = round(len(clean) / max(len(df), 1) * 100.0, 1)

    rfm = compute_rfm_table(clean, "customer_id", "transaction_date", "total_spent")
    scaler = StandardScaler()
    X_rfm = scaler.fit_transform(np.log1p(rfm[["recency_days", "frequency", "monetary"]]))
    km = KMeans(n_clusters=4, random_state=42, n_init=10)
    rfm["cluster"] = km.fit_predict(X_rfm)

    cluster_summary = (
        rfm.groupby("cluster")
        .agg(
            customers=("customer_id", "count"),
            avg_recency=("recency_days", "mean"),
            avg_frequency=("frequency", "mean"),
            avg_monetary=("monetary", "mean"),
            total_revenue=("monetary", "sum"),
        )
        .sort_values("avg_monetary", ascending=False)
    )
    total_rev = float(cluster_summary["total_revenue"].sum())
    cluster_summary["revenue_share_pct"] = (cluster_summary["total_revenue"] / max(total_rev, 1.0)) * 100.0

    apply_executive_theme()
    fig, ax = plt.subplots(figsize=(9.2, 5.0))
    sns.scatterplot(
        data=rfm,
        x="frequency",
        y="monetary",
        hue="cluster",
        palette="viridis",
        alpha=0.75,
        s=55,
        ax=ax,
    )
    ax.set_title("Customer RFM Segmentation (K-Means, k=4)")
    ax.set_xlabel("Purchase Frequency (Transactions)")
    ax.set_ylabel("Total Monetary Value")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "consumer_rfm_segments.png")
    plt.close(fig)

    top_cats = clean.groupby("category")["total_spent"].sum().sort_values(ascending=False).head(5)
    return {
        "contract": contract.to_dict(),
        "raw_rows": int(len(df)),
        "clean_rows": int(len(clean)),
        "row_retention_pct": retention_pct,
        "unique_customers": int(len(rfm)),
        "total_clean_revenue": round(float(clean["total_spent"].sum()), 2),
        "top_segment_revenue_share_pct": round(float(cluster_summary.iloc[0]["revenue_share_pct"]), 1),
        "top_categories_by_revenue": {str(k): round(float(v), 2) for k, v in top_cats.items()},
    }


def audit_macro_health() -> dict[str, Any]:
    path = ROOT / "projects" / "macro_health_resilience" / "data" / "owid-covid-data.csv"
    usecols = ["location", "date", "new_cases", "new_deaths", "total_cases", "total_deaths", "people_fully_vaccinated_per_hundred"]
    df = pd.read_csv(path, usecols=usecols, low_memory=False)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")

    india = df[df["location"] == "India"].sort_values("date").copy()
    india["cases_7d"] = india["new_cases"].fillna(0).rolling(7, min_periods=1).mean()
    india["deaths_7d"] = india["new_deaths"].fillna(0).rolling(7, min_periods=1).mean()

    peak_case_row = india.loc[india["cases_7d"].idxmax()]
    peak_death_row = india.loc[india["deaths_7d"].idxmax()]
    lag_days = int((peak_death_row["date"] - peak_case_row["date"]).days)

    apply_executive_theme()
    fig, ax1 = plt.subplots(figsize=(10.2, 4.9))
    sub = india[india["date"] >= "2020-03-01"]
    ax1.plot(sub["date"], sub["cases_7d"], color="#0f4c81", linewidth=2, label="7-day avg cases")
    ax1.set_ylabel("Daily Cases (7-day avg)", color="#0f4c81")
    ax1.set_xlabel("Date")
    ax2 = ax1.twinx()
    ax2.plot(sub["date"], sub["deaths_7d"], color="#ef4444", linewidth=1.6, alpha=0.85, label="7-day avg deaths")
    ax2.set_ylabel("Daily Deaths (7-day avg)", color="#ef4444")
    ax2.spines["top"].set_visible(False)
    ax1.set_title("India COVID-19 Case vs. Mortality Surge Dynamics (Peak Lag Analysis)")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "macro_india_surge_lag.png")
    plt.close(fig)

    return {
        "total_rows_loaded": int(len(df)),
        "countries_tracked": int(df["location"].nunique()),
        "india_date_range": [
            india["date"].min().strftime("%Y-%m-%d"),
            india["date"].max().strftime("%Y-%m-%d"),
        ],
        "india_peak_7d_cases": round(float(peak_case_row["cases_7d"]), 0),
        "india_peak_7d_cases_date": peak_case_row["date"].strftime("%Y-%m-%d"),
        "india_peak_7d_deaths": round(float(peak_death_row["deaths_7d"]), 0),
        "india_peak_7d_deaths_date": peak_death_row["date"].strftime("%Y-%m-%d"),
        "peak_case_to_death_lag_days": lag_days,
    }


def audit_risk_survival() -> dict[str, Any]:
    path = ROOT / "projects" / "risk_survival_modeling" / "data" / "titanic_1M.csv"
    df = pd.read_csv(path, nrows=120_000, low_memory=False)
    contract = profile_contract(df, "titanic_1M.csv (first 120k stratified audit sample)")

    features = ["Pclass", "Sex", "Age", "SibSp", "Parch", "Fare", "Embarked"]
    X = df[features]
    y = df["Survived"].astype(int).to_numpy()

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, stratify=y, random_state=42)

    prep = ColumnTransformer(
        transformers=[
            ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())]), ["Pclass", "Age", "SibSp", "Parch", "Fare"]),
            ("cat", Pipeline([("imp", SimpleImputer(strategy="most_frequent")), ("ohe", OneHotEncoder(handle_unknown="ignore", sparse_output=False))]), ["Sex", "Embarked"]),
        ]
    )

    logit = Pipeline([("prep", prep), ("clf", LogisticRegression(max_iter=1000, random_state=42))])
    hgb = Pipeline([("prep", prep), ("clf", HistGradientBoostingClassifier(max_iter=180, learning_rate=0.06, max_depth=6, random_state=42))])

    logit.fit(X_train, y_train)
    hgb.fit(X_train, y_train)

    p_logit = logit.predict_proba(X_test)[:, 1]
    p_hgb = hgb.predict_proba(X_test)[:, 1]

    card_logit = compute_binary_scorecard(y_test, p_logit, threshold=0.50)
    card_hgb = compute_binary_scorecard(y_test, p_hgb, threshold=0.50)

    apply_executive_theme()
    fig, ax = plt.subplots(figsize=(8.6, 4.6))
    comp = pd.DataFrame(
        [
            {"Model": "Logistic Regression", "Metric": "ROC-AUC", "Score": card_logit["roc_auc"]},
            {"Model": "HistGradientBoosting", "Metric": "ROC-AUC", "Score": card_hgb["roc_auc"]},
            {"Model": "Logistic Regression", "Metric": "PR-AUC", "Score": card_logit["pr_auc"]},
            {"Model": "HistGradientBoosting", "Metric": "PR-AUC", "Score": card_hgb["pr_auc"]},
            {"Model": "Logistic Regression", "Metric": "KS Statistic", "Score": card_logit["ks_statistic"]},
            {"Model": "HistGradientBoosting", "Metric": "KS Statistic", "Score": card_hgb["ks_statistic"]},
        ]
    )
    sns.barplot(data=comp, x="Metric", y="Score", hue="Model", palette=["#0f4c81", "#f59e0b"], ax=ax)
    ax.set_ylim(0, 1.0)
    ax.set_title("Risk Survival Model Scorecard (30k Held-Out Test Split)")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "risk_model_scorecard.png")
    plt.close(fig)

    return {
        "contract": contract.to_dict(),
        "sample_rows": int(len(df)),
        "target_rate_pct": round(float(y.mean() * 100.0), 2),
        "logistic_regression": card_logit,
        "hist_gradient_boosting": card_hgb,
    }


def audit_sports_operations() -> dict[str, Any]:
    matches_path = ROOT / "projects" / "sports_operations_analytics" / "data" / "IPL_Matches_2008_2022.csv"
    matches = pd.read_csv(matches_path, low_memory=False)
    contract = profile_contract(matches, "IPL_Matches_2008_2022.csv")

    valid = matches.dropna(subset=["WinningTeam"]).copy()
    played = pd.concat([valid["Team1"], valid["Team2"]]).value_counts()
    wins = valid["WinningTeam"].value_counts()
    board = pd.DataFrame({"matches": played, "wins": wins}).fillna(0)
    board["win_pct"] = (board["wins"] / board["matches"]) * 100.0
    board = board[board["matches"] >= 50].sort_values("win_pct", ascending=False).head(8)

    toss_win_rate = round(float((valid["TossWinner"] == valid["WinningTeam"]).mean() * 100.0), 2)

    apply_executive_theme()
    fig, ax = plt.subplots(figsize=(9.5, 4.9))
    plot_df = board.reset_index().rename(columns={"index": "team"})
    sns.barplot(data=plot_df, x="win_pct", y="team", color="#10b981", ax=ax)
    ax.axvline(50, color="#334155", linestyle="--", linewidth=1.2)
    ax.set_title("IPL Franchise Win Share (Min. 50 Matches, 2008–2022)")
    ax.set_xlabel("Win Percentage (%)")
    ax.set_ylabel("")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "sports_franchise_win_share.png")
    plt.close(fig)

    return {
        "contract": contract.to_dict(),
        "total_matches": int(len(matches)),
        "seasons": [str(matches["Season"].min()), str(matches["Season"].max())] if "Season" in matches.columns else [],
        "toss_winner_match_win_pct": toss_win_rate,
        "top_franchises": [
            {"team": str(idx), "matches": int(r["matches"]), "win_pct": round(float(r["win_pct"]), 1)}
            for idx, r in board.head(5).iterrows()
        ],
    }


def write_executive_summary(metrics: dict[str, Any]) -> None:
    vf = metrics["venture_finance_india"]
    cv = metrics["consumer_value_analytics"]
    mh = metrics["macro_health_resilience"]
    rs = metrics["risk_survival_modeling"]
    sp = metrics["sports_operations_analytics"]

    lines = [
        "# Executive Summary — Cross-Domain Analytics Portfolio",
        "",
        "All metrics below are computed deterministically by `scripts/run_audits.py` from the repository's raw CSV datasets.",
        "",
        "| Service Line | Project | Dataset Scale | Headline Quantitative Finding |",
        "|---|---|---|---|",
        f"| Deals / PE & VC Advisory | **Venture Finance India** | {vf['total_deals']:,} deals | Top 3 hubs capture **{vf['top_3_hub_capital_share_pct']}%** of ${vf['total_disclosed_usd_billions']}B disclosed capital; **{vf['undisclosed_amount_pct']}%** lack disclosed ticket size. |",
        f"| Customer & Growth Strategy | **Consumer Value Analytics** | {cv['raw_rows']:,} POS rows | Cleaning retains **{cv['row_retention_pct']}%** of records; top RFM segment drives **{cv['top_segment_revenue_share_pct']}%** of clean revenue. |",
        f"| Macro & Public Policy | **Macro Health Resilience** | {mh['total_rows_loaded']:,} rows ({mh['countries_tracked']} regions) | India 7-day average cases peaked at **{mh['india_peak_7d_cases']:,.0f}** ({mh['india_peak_7d_cases_date']}), leading peak deaths by **{mh['peak_case_to_death_lag_days']} days**. |",
        f"| Financial Risk & Credit Modeling | **Risk Survival Modeling** | {rs['sample_rows']:,} audit sample | `HistGradientBoosting` reaches **ROC-AUC {rs['hist_gradient_boosting']['roc_auc']:.3f}**, **KS {rs['hist_gradient_boosting']['ks_statistic']:.3f}**, **Brier {rs['hist_gradient_boosting']['brier_score']:.3f}** vs. Logistic ROC-AUC {rs['logistic_regression']['roc_auc']:.3f}. |",
        f"| Operations & Benchmarking | **Sports Operations Analytics** | {sp['total_matches']:,} IPL matches | Toss winners win **{sp['toss_winner_match_win_pct']}%** of matches; **{sp['top_franchises'][0]['team']}** leads win share (**{sp['top_franchises'][0]['win_pct']}%**). |",
        "",
        "## Generated Visuals (`reports/figures/`)",
        "- `venture_city_concentration.png`",
        "- `consumer_rfm_segments.png`",
        "- `macro_india_surge_lag.png`",
        "- `risk_model_scorecard.png`",
        "- `sports_franchise_win_share.png`",
        "",
        "## Reproducibility",
        "```bash",
        "pip install -r requirements-dev.txt",
        "PYTHONPATH=src python scripts/run_audits.py",
        "pytest -q",
        "```",
        "",
    ]
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    metrics = {
        "venture_finance_india": audit_venture_finance(),
        "consumer_value_analytics": audit_consumer_value(),
        "macro_health_resilience": audit_macro_health(),
        "risk_survival_modeling": audit_risk_survival(),
        "sports_operations_analytics": audit_sports_operations(),
    }
    METRICS_PATH.parent.mkdir(parents=True, exist_ok=True)
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    write_executive_summary(metrics)
    print(f"Wrote {METRICS_PATH}, {SUMMARY_PATH}, and 5 figures in {FIG_DIR}")


if __name__ == "__main__":
    main()
