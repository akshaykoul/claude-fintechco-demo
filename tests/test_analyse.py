"""Tests for analyse.py."""

from pathlib import Path
import sys

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from analyse import moving_average, summary_stats, to_dataframe

SAMPLE_DATA = {
    "series_id": "UNRATE",
    "observations": [
        {"date": "2023-01-01", "value": "3.4"},
        {"date": "2023-02-01", "value": "3.6"},
        {"date": "2023-03-01", "value": "3.5"},
        {"date": "2023-04-01", "value": "3.8"},
    ],
}


def test_to_dataframe_shape():
    df = to_dataframe(SAMPLE_DATA)
    assert len(df) == 4
    assert "value" in df.columns


def test_to_dataframe_drops_invalid():
    data = {
        "series_id": "TEST",
        "observations": [
            {"date": "2023-01-01", "value": "."},  # FRED uses "." for missing
            {"date": "2023-02-01", "value": "3.6"},
        ],
    }
    df = to_dataframe(data)
    assert len(df) == 1


def test_summary_stats_keys():
    df = to_dataframe(SAMPLE_DATA)
    stats = summary_stats(df)
    for key in ("min", "max", "mean", "latest", "latest_date", "change"):
        assert key in stats


def test_moving_average_column():
    df = to_dataframe(SAMPLE_DATA)
    df = moving_average(df, window=3)
    assert "ma_3" in df.columns
