from __future__ import annotations

import re

import numpy as np
import pandas as pd

_CITY_ALIASES: dict[str, str] = {
    "bangalore": "Bengaluru",
    "bengaluru": "Bengaluru",
    "bengalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "gurugram": "Gurugram",
    "new delhi": "Delhi NCR",
    "delhi": "Delhi NCR",
    "noida": "Delhi NCR",
    "faridabad": "Delhi NCR",
    "bombay": "Mumbai",
    "mumbai": "Mumbai",
    "navi mumbai": "Mumbai",
    "pune": "Pune",
    "hyderabad": "Hyderabad",
    "chennai": "Chennai",
    "madras": "Chennai",
    "kolkata": "Kolkata",
    "calcutta": "Kolkata",
    "ahmedabad": "Ahmedabad",
    "jaipur": "Jaipur",
}

_UNDISCLOSED_TOKENS = {"", "undisclosed", "unknown", "n/a", "na", "none", "nan", "-"}


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize column names to clean snake_case identifiers."""
    out = df.copy()
    cleaned: list[str] = []
    for raw in out.columns:
        text = str(raw).replace("\xa0", " ").strip().lower()
        text = re.sub(r"[^a-z0-9]+", "_", text).strip("_")
        cleaned.append(text)
    out.columns = cleaned
    return out


def canonicalize_indian_city(raw: object) -> str | None:
    """Map noisy Indian startup hub aliases (including slash-delimited values) to canonical hubs."""
    if raw is None or (isinstance(raw, float) and np.isnan(raw)):
        return None
    text = str(raw).replace("\xa0", " ").strip()
    if not text or text.lower() in _UNDISCLOSED_TOKENS:
        return None
    primary = re.split(r"[/,|]", text)[0].strip().lower()
    primary = re.sub(r"\s+", " ", primary)
    if primary in _CITY_ALIASES:
        return _CITY_ALIASES[primary]
    return primary.title()


def parse_currency_usd(raw: object) -> float:
    """Parse messy USD funding strings (including Indian comma grouping) to floats."""
    if raw is None or (isinstance(raw, float) and np.isnan(raw)):
        return float("nan")
    text = str(raw).replace("\xa0", "").replace("$", "").replace(",", "").strip()
    text = text.replace("+", "").replace(" ", "")
    if text.lower() in _UNDISCLOSED_TOKENS:
        return float("nan")
    match = re.match(r"^(\d+(?:\.\d+)?)$", text)
    if match:
        val = float(match.group(1))
        return val if val > 0 else float("nan")
    return float("nan")
