"""Risk scoring for economic time-series data."""

import pandas as pd

# Thresholds for UNRATE-based risk classification
THRESHOLDS = {
    "LOW":    (0.0, 4.0),
    "MEDIUM": (4.0, 6.0),
    "HIGH":   (6.0, float("inf")),
}


def score_value(value: float) -> str:
    """Return LOW, MEDIUM, or HIGH for a single unemployment rate value."""
    for label, (low, high) in THRESHOLDS.items():
        if low <= value < high:
            return label
    return "HIGH"


def score_series(df: pd.DataFrame) -> pd.DataFrame:
    """Append a 'risk' column to a DataFrame with a 'value' column."""
    df = df.copy()
    df["risk"] = df["value"].apply(score_value)
    return df


def latest_score(df: pd.DataFrame) -> dict:
    """Return the most recent date, value, and risk score."""
    scored = score_series(df)
    row = scored.iloc[-1]
    return {
        "date": scored.index[-1].strftime("%Y-%m-%d"),
        "value": round(row["value"], 2),
        "risk": row["risk"],
    }
