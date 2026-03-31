"""Risk scoring for economic time-series data."""

import pandas as pd

from analyse import momentum, volatility

THRESHOLDS = {
    "LOW":    (0.0, 4.0),
    "MEDIUM": (4.0, 6.0),
    "HIGH":   (6.0, float("inf")),
}

_TREND_ADJ = {"rising": 0.2, "stable": 0.0, "falling": -0.2}


def score_value(value: float) -> str:
    """Classify a single unemployment rate value."""
    for label, (lo, hi) in THRESHOLDS.items():
        if lo <= value < hi:
            return label
    return "HIGH"


def detect_trend(df: pd.DataFrame, window: int = 3) -> str:
    """Compare last N months avg vs prior N months avg to detect direction."""
    if len(df) < window * 2:
        return "stable"
    recent = df["value"].iloc[-window:].mean()
    prior  = df["value"].iloc[-window * 2 : -window].mean()
    delta  = recent - prior
    if delta >  0.1:
        return "rising"
    if delta < -0.1:
        return "falling"
    return "stable"


def score_with_trend(value: float, trend: str) -> str:
    """Risk score adjusted by trend direction (rising = +0.2pp effective value)."""
    return score_value(value + _TREND_ADJ.get(trend, 0.0))


def composite_score(value: float, trend: str, vol: float) -> int:
    """
    0–100 composite risk index:
      60 pts from level (anchored at 3%, scaled over 5pp)
      25 pts from trend direction
      15 pts from 12-month volatility
    """
    level_pts = min(60.0, max(0.0, (value - 3.0) / 5.0 * 60.0))
    trend_pts = {"rising": 25, "stable": 10, "falling": 0}.get(trend, 10)
    vol_pts   = min(15.0, vol * 30.0)
    return round(level_pts + trend_pts + vol_pts)


def score_series(df: pd.DataFrame) -> pd.DataFrame:
    """Append a 'risk' column to a value DataFrame."""
    df = df.copy()
    df["risk"] = df["value"].apply(score_value)
    return df


def latest_score(df: pd.DataFrame) -> dict:
    """Return the full current risk assessment including trend and composite score."""
    scored = score_series(df)
    row    = scored.iloc[-1]
    trend  = detect_trend(df)
    vol    = volatility(df)
    mom    = momentum(df)
    return {
        "date":           scored.index[-1].strftime("%Y-%m-%d"),
        "value":          round(row["value"], 2),
        "risk":           row["risk"],
        "trend":          trend,
        "trend_risk":     score_with_trend(row["value"], trend),
        "momentum_3m":    mom,
        "volatility_12m": vol,
        "composite":      composite_score(row["value"], trend, vol),
    }
