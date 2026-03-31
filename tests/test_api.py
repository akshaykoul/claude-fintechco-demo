"""Tests for api.py Flask endpoints."""

from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from api import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_summary_returns_stats(client):
    response = client.get("/summary")
    assert response.status_code == 200
    data = response.get_json()
    assert "stats" in data
    assert "latest" in data["stats"]


def test_risk_latest(client):
    response = client.get("/risk/latest")
    assert response.status_code == 200
    data = response.get_json()
    assert "risk" in data
    assert data["risk"] in ("LOW", "MEDIUM", "HIGH")


def test_risk_history(client):
    response = client.get("/risk/history")
    assert response.status_code == 200
    data = response.get_json()
    assert "history" in data
    assert len(data["history"]) > 0
    assert "risk" in data["history"][0]
