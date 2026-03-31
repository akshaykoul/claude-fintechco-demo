"""Analyse economic time-series data."""

import pandas as pd


def to_dataframe(data: dict) -> pd.DataFrame:
    """Convert FRED observations dict to a cleaned DataFrame."""
    df = pd.DataFrame(data["observations"])
    df["date"] = pd.to_datetime(df["date"])
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=["value"]).set_index("date").sort_index()
    return df[["value"]]


def summary_stats(df: pd.DataFrame) -> dict:
    """Return key summary statistics for the series."""
    series = df["value"]
    return {
        "min": round(series.min(), 2),
        "max": round(series.max(), 2),
        "mean": round(series.mean(), 2),
        "latest": round(series.iloc[-1], 2),
        "latest_date": series.index[-1].strftime("%Y-%m-%d"),
        "change": round(series.iloc[-1] - series.iloc[0], 2),
    }


def moving_average(df: pd.DataFrame, window: int = 3) -> pd.DataFrame:
    """Append a rolling moving average column."""
    df = df.copy()
    df[f"ma_{window}"] = df["value"].rolling(window).mean()
    return df
