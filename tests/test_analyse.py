"""Tests for analyse.py."""

from pathlib import Path
import sys

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from analyse import momentum, moving_average, summary_stats, to_dataframe, volatility

SAMPLE_DATA = {
    "series_id": "UNRATE",
    "observations": [
        {"date": "2023-01-01", "value": "3.4"},
        {"date": "2023-02-01", "value": "3.6"},
        {"date": "2023-03-01", "value": "3.5"},
        {"date": "2023-04-01", "value": "3.8"},
    ],
}


# ── to_dataframe ──

def test_to_dataframe_shape():
    df = to_dataframe(SAMPLE_DATA)
    assert len(df) == 4
    assert "value" in df.columns


def test_to_dataframe_drops_fred_missing():
    data = {
        "series_id": "TEST",
        "observations": [
            {"date": "2023-01-01", "value": "."},
            {"date": "2023-02-01", "value": "3.6"},
        ],
    }
    df = to_dataframe(data)
    assert len(df) == 1


def test_to_dataframe_single_row():
    data = {"series_id": "TEST", "observations": [{"date": "2023-01-01", "value": "4.0"}]}
    df = to_dataframe(data)
    assert len(df) == 1
    assert df["value"].iloc[0] == 4.0


def test_to_dataframe_all_missing():
    data = {"series_id": "TEST", "observations": [
        {"date": "2023-01-01", "value": "."},
        {"date": "2023-02-01", "value": "."},
    ]}
    df = to_dataframe(data)
    assert len(df) == 0


def test_to_dataframe_mid_series_missing():
    data = {
        "series_id": "TEST",
        "observations": [
            {"date": "2023-01-01", "value": "3.0"},
            {"date": "2023-02-01", "value": "."},
            {"date": "2023-03-01", "value": "5.0"},
        ],
    }
    df = to_dataframe(data)
    assert len(df) == 2


# ── summary_stats ──

def test_summary_stats_keys():
    df = to_dataframe(SAMPLE_DATA)
    stats = summary_stats(df)
    for key in ("min", "max", "mean", "median", "std", "latest", "latest_date", "change"):
        assert key in stats


def test_summary_stats_values():
    df = to_dataframe(SAMPLE_DATA)
    stats = summary_stats(df)
    assert stats["min"] == 3.4
    assert stats["max"] == 3.8
    assert stats["latest"] == 3.8
    assert stats["change"] == round(3.8 - 3.4, 2)


# ── moving_average ──

def test_moving_average_column():
    df = to_dataframe(SAMPLE_DATA)
    df = moving_average(df, window=3)
    assert "ma_3" in df.columns


def test_moving_average_first_values_nan():
    df = to_dataframe(SAMPLE_DATA)
    df = moving_average(df, window=3)
    assert pd.isna(df["ma_3"].iloc[0])
    assert pd.isna(df["ma_3"].iloc[1])
    assert not pd.isna(df["ma_3"].iloc[2])


# ── momentum ──

def test_momentum_positive():
    df = to_dataframe({
        "series_id": "TEST",
        "observations": [
            {"date": f"2023-0{i+1}-01", "value": str(v)}
            for i, v in enumerate([3.0, 3.2, 3.5, 4.0])
        ],
    })
    # periods=3: 4.0 - 3.0 = 1.0
    assert momentum(df, periods=3) == 1.0


def test_momentum_too_short_returns_zero():
    df = to_dataframe({
        "series_id": "TEST",
        "observations": [
            {"date": "2023-01-01", "value": "3.0"},
            {"date": "2023-02-01", "value": "3.5"},
        ],
    })
    assert momentum(df, periods=3) == 0.0


# ── volatility ──

def test_volatility_constant_series():
    data = {"series_id": "TEST", "observations": [
        {"date": f"2023-{i:02d}-01" if i >= 10 else f"2023-0{i}-01", "value": "4.0"}
        for i in range(1, 13)
    ]}
    df = to_dataframe(data)
    assert volatility(df) == 0.0


def test_volatility_positive_for_varying_series():
    df = to_dataframe(SAMPLE_DATA)
    assert volatility(df, window=4) > 0.0


def test_volatility_single_row():
    data = {"series_id": "TEST", "observations": [{"date": "2023-01-01", "value": "4.0"}]}
    df = to_dataframe(data)
    assert volatility(df) == 0.0
