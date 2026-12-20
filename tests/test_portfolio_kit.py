import numpy as np
import pandas as pd

from portfolio_kit.analytics import compute_binary_scorecard, compute_rfm_table, compute_rolling_growth
from portfolio_kit.cleaning import canonicalize_indian_city, normalize_columns, parse_currency_usd
from portfolio_kit.validation import profile_contract


def test_normalize_columns():
    df = pd.DataFrame({"  City  Location ": [1], "Amount (in USD)": [2]})
    norm = normalize_columns(df)
    assert list(norm.columns) == ["city_location", "amount_in_usd"]


def test_canonicalize_indian_city_aliases():
    assert canonicalize_indian_city("Bangalore") == "Bengaluru"
    assert canonicalize_indian_city("Bangalore / San Mateo") == "Bengaluru"
    assert canonicalize_indian_city("Gurgaon") == "Gurugram"
    assert canonicalize_indian_city("New Delhi") == "Delhi NCR"
    assert canonicalize_indian_city("undisclosed") is None


def test_parse_currency_usd_handles_indian_grouping_and_text():
    assert parse_currency_usd("20,00,00,000") == 200_000_000.0
    assert parse_currency_usd("$1,500,000+") == 1_500_000.0
    assert np.isnan(parse_currency_usd("undisclosed"))
    assert np.isnan(parse_currency_usd("unknown"))


def test_profile_contract_checks_schema_and_nulls():
    df = pd.DataFrame({"a": [1, 1, None], "b": ["x", "x", "y"]})
    rep = profile_contract(df, "sample", required_columns=("a", "c"))
    assert rep.rows == 3
    assert rep.duplicate_rows == 1
    assert rep.missing_cells == 1
    assert not rep.schema_pass
    assert rep.missing_required_columns == ["c"]


def test_binary_scorecard_and_rfm():
    y_true = np.array([0, 0, 1, 1])
    y_prob = np.array([0.1, 0.2, 0.8, 0.9])
    card = compute_binary_scorecard(y_true, y_prob, threshold=0.5)
    assert card["roc_auc"] == 1.0
    assert card["ks_statistic"] == 1.0
    assert card["brier_score"] < 0.05

    orders = pd.DataFrame(
        {
            "cust": ["C1", "C1", "C2"],
            "dt": ["2025-01-01", "2025-01-10", "2025-01-05"],
            "amt": [100.0, 50.0, 200.0],
        }
    )
    rfm = compute_rfm_table(orders, "cust", "dt", "amt")
    c1 = rfm[rfm["cust"] == "C1"].iloc[0]
    assert c1["frequency"] == 2
    assert c1["monetary"] == 150.0
    assert c1["recency_days"] == 1

    growth = compute_rolling_growth(pd.Series([10.0, 10.0, 12.0, 14.0]), window=2)
    assert len(growth) == 4
