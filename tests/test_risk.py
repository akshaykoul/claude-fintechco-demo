"""Tests for risk.py."""

from pathlib import Path
import sys

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from risk import (
    composite_score, detect_trend, latest_score,
    score_series, score_value, score_with_trend,
)


def make_df(values: list) -> pd.DataFrame:
    dates = pd.date_range("2023-01-01", periods=len(values), freq="MS")
    return pd.DataFrame({"value": values}, index=dates)


# ── score_value ──

def test_score_low():
    assert score_value(3.5) == "LOW"


def test_score_medium():
    assert score_value(5.0) == "MEDIUM"


def test_score_high():
    assert score_value(7.2) == "HIGH"


def test_score_boundary_low_medium():
    assert score_value(4.0) == "MEDIUM"


def test_score_boundary_medium_high():
    assert score_value(6.0) == "HIGH"


def test_score_zero():
    assert score_value(0.0) == "LOW"


# ── score_series ──

def test_score_series_adds_column():
    df = make_df([3.4, 5.1, 6.5])
    scored = score_series(df)
    assert "risk" in scored.columns
    assert list(scored["risk"]) == ["LOW", "MEDIUM", "HIGH"]


# ── detect_trend ──

def test_detect_trend_rising():
    df = make_df([3.0, 3.0, 3.0, 4.5, 4.8, 5.0])
    assert detect_trend(df, window=3) == "rising"


def test_detect_trend_falling():
    df = make_df([5.0, 5.0, 5.0, 3.5, 3.0, 2.5])
    assert detect_trend(df, window=3) == "falling"


def test_detect_trend_stable():
    df = make_df([4.0, 4.0, 4.0, 4.0, 4.0, 4.0])
    assert detect_trend(df, window=3) == "stable"


def test_detect_trend_too_short():
    df = make_df([4.0, 4.5])
    assert detect_trend(df, window=3) == "stable"


# ── score_with_trend ──

def test_score_with_trend_rising_promotes():
    # 3.9% rising: effective 4.1% → MEDIUM
    assert score_with_trend(3.9, "rising") == "MEDIUM"


def test_score_with_trend_falling_demotes():
    # 4.1% falling: effective 3.9% → LOW
    assert score_with_trend(4.1, "falling") == "LOW"


def test_score_with_trend_stable_unchanged():
    assert score_with_trend(4.4, "stable") == score_value(4.4)


# ── composite_score ──

def test_composite_score_in_range():
    for val in [2.0, 4.4, 7.0, 10.0]:
        for trend in ["rising", "stable", "falling"]:
            score = composite_score(val, trend, 0.3)
            assert 0 <= score <= 100


def test_composite_score_rising_higher_than_falling():
    assert composite_score(4.4, "rising", 0.2) > composite_score(4.4, "falling", 0.2)


# ── latest_score ──

def test_latest_score_returns_last_row():
    df = make_df([3.4, 3.9, 5.5])
    result = latest_score(df)
    assert result["risk"] == "MEDIUM"
    assert result["value"] == 5.5


def test_latest_score_has_all_fields():
    df = make_df([3.4, 3.9, 4.2, 4.4, 4.5, 4.3])
    result = latest_score(df)
    for key in ("date", "value", "risk", "trend", "trend_risk",
                "momentum_3m", "volatility_12m", "composite"):
        assert key in result


def test_latest_score_composite_in_range():
    df = make_df([3.4, 3.9, 4.2, 4.4, 4.5, 4.3])
    result = latest_score(df)
    assert 0 <= result["composite"] <= 100
