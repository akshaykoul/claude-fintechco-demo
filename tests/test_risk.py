"""Tests for risk.py."""

from pathlib import Path
import sys

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from risk import latest_score, score_series, score_value


def make_df(values: list) -> pd.DataFrame:
    dates = pd.date_range("2023-01-01", periods=len(values), freq="MS")
    return pd.DataFrame({"value": values}, index=dates)


def test_score_low():
    assert score_value(3.5) == "LOW"


def test_score_medium():
    assert score_value(5.0) == "MEDIUM"


def test_score_high():
    assert score_value(7.2) == "HIGH"


def test_score_boundary():
    # 4.0 is the boundary between LOW and MEDIUM
    assert score_value(4.0) == "MEDIUM"


def test_score_series_adds_column():
    df = make_df([3.4, 5.1, 6.5])
    scored = score_series(df)
    assert "risk" in scored.columns
    assert list(scored["risk"]) == ["LOW", "MEDIUM", "HIGH"]


def test_latest_score_returns_last_row():
    df = make_df([3.4, 3.9, 5.5])
    result = latest_score(df)
    assert result["risk"] == "MEDIUM"
    assert result["value"] == 5.5
