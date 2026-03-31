"""Tests for api.py Flask endpoints."""

from pathlib import Path
import sys
import os

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from api import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


# ── Core ──

def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"


# ── Summary / Meta ──

def test_summary_returns_stats(client):
    r = client.get("/summary")
    assert r.status_code == 200
    data = r.get_json()
    assert "stats" in data
    for key in ("min", "max", "mean", "median", "std", "latest"):
        assert key in data["stats"]


def test_meta_structure(client):
    r = client.get("/meta")
    assert r.status_code == 200
    data = r.get_json()
    for key in ("range", "total", "latest", "yoy_change", "yoy_direction"):
        assert key in data


# ── Risk ──

def test_risk_latest_has_required_fields(client):
    r = client.get("/risk/latest")
    assert r.status_code == 200
    data = r.get_json()
    for key in ("risk", "value", "trend", "trend_risk", "composite",
                "momentum_3m", "volatility_12m"):
        assert key in data
    assert data["risk"] in ("LOW", "MEDIUM", "HIGH")
    assert data["trend"] in ("rising", "falling", "stable")
    assert 0 <= data["composite"] <= 100


def test_risk_history(client):
    r = client.get("/risk/history")
    assert r.status_code == 200
    data = r.get_json()
    assert "history" in data
    assert len(data["history"]) > 0
    assert "risk" in data["history"][0]


def test_risk_distribution(client):
    r = client.get("/risk/distribution")
    assert r.status_code == 200
    data = r.get_json()
    for level in ("LOW", "MEDIUM", "HIGH"):
        assert level in data
        assert "count" in data[level]
        assert "pct" in data[level]


# ── Insight ──

def test_insight_structure(client):
    r = client.get("/insight")
    assert r.status_code == 200
    data = r.get_json()
    for key in ("sentence", "risk", "trend", "trend_risk", "composite",
                "momentum", "change", "latest", "as_of"):
        assert key in data


# ── Timeseries / Scatter ──

def test_timeseries_returns_list(client):
    r = client.get("/timeseries")
    data = r.get_json()
    assert isinstance(data, list)
    assert len(data) > 0
    assert all(k in data[0] for k in ("date", "value", "ma3"))


def test_scatter_returns_pairs(client):
    r = client.get("/scatter")
    data = r.get_json()
    assert isinstance(data, list)
    assert len(data) > 0
    assert all(k in data[0] for k in ("date", "unemployment", "inflation"))


# ── Regression ──

def test_regression_structure(client):
    r = client.get("/regression")
    assert r.status_code == 200
    data = r.get_json()
    for key in ("slope", "intercept", "r_squared", "x_min", "x_max", "n"):
        assert key in data


def test_regression_r_squared_in_range(client):
    data = client.get("/regression").get_json()
    assert -1.0 <= data["r_squared"] <= 1.0


def test_regression_x_range(client):
    data = client.get("/regression").get_json()
    assert data["x_min"] < data["x_max"]


# ── Stats / Correlation ──

def test_stats_full(client):
    r = client.get("/stats/full")
    assert r.status_code == 200
    data = r.get_json()
    assert "unemployment" in data
    assert "inflation" in data


def test_correlation(client):
    r = client.get("/correlation")
    data = r.get_json()
    assert "correlation" in data
    assert "interpretation" in data
    assert -1.0 <= data["correlation"] <= 1.0


# ── Chat ──

def test_chat_missing_message(client):
    r = client.post("/chat", json={})
    assert r.status_code == 400


def test_chat_empty_message(client):
    r = client.post("/chat", json={"message": "   "})
    assert r.status_code == 400


def test_chat_no_api_key(client):
    saved = os.environ.pop("ANTHROPIC_API_KEY", None)
    r = client.post("/chat", json={"message": "hello"})
    assert r.status_code == 503
    assert "error" in r.get_json()
    if saved:
        os.environ["ANTHROPIC_API_KEY"] = saved
