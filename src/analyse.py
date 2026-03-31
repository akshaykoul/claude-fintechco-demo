"""Analyse economic time-series data."""

import pandas as pd


def to_dataframe(data: dict) -> pd.DataFrame:
    """Convert FRED observations dict to a cleaned DataFrame."""
    df = pd.DataFrame(data["observations"])
    df["date"]  = pd.to_datetime(df["date"])
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=["value"]).set_index("date").sort_index()
    return df[["value"]]


def summary_stats(df: pd.DataFrame) -> dict:
    """Return key summary statistics for the series."""
    series = df["value"]
    return {
        "min":         round(series.min(), 2),
        "max":         round(series.max(), 2),
        "mean":        round(series.mean(), 2),
        "median":      round(series.median(), 2),
        "std":         round(series.std(), 3),
        "latest":      round(series.iloc[-1], 2),
        "latest_date": series.index[-1].strftime("%Y-%m-%d"),
        "change":      round(series.iloc[-1] - series.iloc[0], 2),
    }


def moving_average(df: pd.DataFrame, window: int = 3) -> pd.DataFrame:
    """Append a rolling moving average column."""
    df = df.copy()
    df[f"ma_{window}"] = df["value"].rolling(window).mean()
    return df


def momentum(df: pd.DataFrame, periods: int = 3) -> float:
    """Rate of change: latest value minus value N periods ago."""
    series = df["value"]
    if len(series) <= periods:
        return 0.0
    return round(float(series.iloc[-1] - series.iloc[-(periods + 1)]), 3)


def volatility(df: pd.DataFrame, window: int = 12) -> float:
    """Rolling std over last N months — proxy for labour market instability."""
    series = df["value"]
    n = min(window, len(series))
    if n < 2:
        return 0.0
    return round(float(series.iloc[-n:].std()), 3)


def load_multi_series() -> pd.DataFrame:
    """Load and join UNRATE + CPIAUCSL from local cache into a single DataFrame."""
    from fetch import load_multi_sample
    raw = load_multi_sample()["series"]

    def _clean(observations: list, col: str) -> pd.DataFrame:
        df = pd.DataFrame(observations)
        df["date"] = pd.to_datetime(df["date"])
        df[col]    = pd.to_numeric(df["value"], errors="coerce")
        return df.set_index("date")[[col]].dropna()

    unrate = _clean(raw["UNRATE"]["observations"],   "unemployment")
    cpi    = _clean(raw["CPIAUCSL"]["observations"], "inflation")
    return unrate.join(cpi)
