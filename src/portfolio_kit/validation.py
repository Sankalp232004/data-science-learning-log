from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import pandas as pd


@dataclass(frozen=True)
class DataContractReport:
    dataset_name: str
    rows: int
    columns: int
    missing_cells: int
    missing_pct: float
    duplicate_rows: int
    duplicate_pct: float
    top_missing_columns: list[dict[str, Any]]
    schema_pass: bool
    missing_required_columns: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def profile_contract(
    df: pd.DataFrame,
    dataset_name: str,
    required_columns: tuple[str, ...] = (),
) -> DataContractReport:
    """Audit schema conformance, null density, and exact duplicates."""
    rows = int(len(df))
    cols = int(df.shape[1])
    total_cells = max(rows * cols, 1)
    missing_cells = int(df.isna().sum().sum())
    dup_rows = int(df.duplicated().sum()) if rows else 0

    null_pct = (df.isna().mean() * 100.0).sort_values(ascending=False)
    top_missing = [
        {"column": str(col), "missing_pct": round(float(pct), 2)}
        for col, pct in null_pct.head(5).items()
        if pct > 0
    ]

    missing_req = sorted(set(required_columns) - set(df.columns))
    return DataContractReport(
        dataset_name=dataset_name,
        rows=rows,
        columns=cols,
        missing_cells=missing_cells,
        missing_pct=round((missing_cells / total_cells) * 100.0, 2),
        duplicate_rows=dup_rows,
        duplicate_pct=round((dup_rows / max(rows, 1)) * 100.0, 2),
        top_missing_columns=top_missing,
        schema_pass=len(missing_req) == 0,
        missing_required_columns=missing_req,
    )
