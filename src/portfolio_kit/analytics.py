from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


def compute_binary_scorecard(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    threshold: float = 0.50,
) -> dict[str, Any]:
    """Compute discrimination, threshold metrics, calibration (Brier), and KS statistic."""
    yt = np.asarray(y_true, dtype=int)
    yp = np.asarray(y_prob, dtype=float)
    pred = (yp >= threshold).astype(int)

    # Credit-risk KS statistic (max separation between positive/negative CDFs).
    pos_scores = np.sort(yp[yt == 1])
    neg_scores = np.sort(yp[yt == 0])
    grid = np.linspace(0.0, 1.0, 201)
    if len(pos_scores) and len(neg_scores):
        cdf_pos = np.searchsorted(pos_scores, grid, side="right") / len(pos_scores)
        cdf_neg = np.searchsorted(neg_scores, grid, side="right") / len(neg_scores)
        ks_stat = float(np.max(np.abs(cdf_neg - cdf_pos)))
    else:
        ks_stat = 0.0

    return {
        "threshold": round(threshold, 2),
        "roc_auc": round(float(roc_auc_score(yt, yp)), 4),
        "pr_auc": round(float(average_precision_score(yt, yp)), 4),
        "brier_score": round(float(brier_score_loss(yt, yp)), 4),
        "ks_statistic": round(ks_stat, 4),
        "precision": round(float(precision_score(yt, pred, zero_division=0)), 4),
        "recall": round(float(recall_score(yt, pred, zero_division=0)), 4),
        "f1": round(float(f1_score(yt, pred, zero_division=0)), 4),
    }


def compute_rfm_table(
    df: pd.DataFrame,
    customer_col: str,
    date_col: str,
    amount_col: str,
) -> pd.DataFrame:
    """Compute Recency, Frequency, Monetary metrics for customer lifecycle segmentation."""
    working = df[[customer_col, date_col, amount_col]].copy()
    working[date_col] = pd.to_datetime(working[date_col], errors="coerce")
    working[amount_col] = pd.to_numeric(working[amount_col], errors="coerce")
    working = working.dropna(subset=[customer_col, date_col, amount_col])
    working = working[working[amount_col] > 0]
    snapshot = working[date_col].max() + pd.Timedelta(days=1)

    rfm = (
        working.groupby(customer_col)
        .agg(
            recency_days=(date_col, lambda s: int((snapshot - s.max()).days)),
            frequency=(date_col, "count"),
            monetary=(amount_col, "sum"),
        )
        .reset_index()
    )
    return rfm


def compute_rolling_growth(series: pd.Series, window: int = 7) -> pd.Series:
    """Compute smoothed rolling average percentage change with divide-by-zero protection."""
    rolling = series.rolling(window=window, min_periods=1).mean()
    return rolling.pct_change().replace([np.inf, -np.inf], np.nan) * 100.0
