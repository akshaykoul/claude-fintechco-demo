"""Tests for fetch.py."""

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from fetch import fetch_series, get_api_key, load_sample


def test_get_api_key_raises_without_env(monkeypatch):
    monkeypatch.delenv("FRED_API_KEY", raising=False)
    with pytest.raises(EnvironmentError):
        get_api_key()


def test_get_api_key_returns_value(monkeypatch):
    monkeypatch.setenv("FRED_API_KEY", "testkey")
    assert get_api_key() == "testkey"


def test_load_sample_returns_observations():
    data = load_sample()
    assert "observations" in data
    assert len(data["observations"]) > 0


def test_fetch_series_parses_response(monkeypatch):
    monkeypatch.setenv("FRED_API_KEY", "testkey")
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "observations": [
            {"date": "2023-01-01", "value": "3.4"},
            {"date": "2023-02-01", "value": "3.6"},
        ]
    }
    mock_response.raise_for_status = MagicMock()

    with patch("fetch.requests.get", return_value=mock_response):
        data = fetch_series("UNRATE", limit=2)

    assert data["series_id"] == "UNRATE"
    assert len(data["observations"]) == 2
