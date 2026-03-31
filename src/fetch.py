"""Fetch economic data from the FRED API."""

import json
import os
from pathlib import Path

import requests

FRED_BASE_URL    = "https://api.stlouisfed.org/fred/series/observations"
FRED_SERIES_URL  = "https://api.stlouisfed.org/fred/series"
SAMPLE_DATA_PATH = Path(__file__).parent.parent / "data" / "sample.json"
MULTI_DATA_PATH  = Path(__file__).parent.parent / "data" / "multi_series_sample.json"

SERIES_META = {
    "UNRATE":   {"title": "Unemployment Rate",               "units": "Percent"},
    "CPIAUCSL": {"title": "CPI Inflation (YoY)",             "units": "Percent"},
    "FEDFUNDS": {"title": "Federal Funds Effective Rate",    "units": "Percent"},
}


def get_api_key() -> str:
    key = os.environ.get("FRED_API_KEY")
    if not key:
        raise EnvironmentError("FRED_API_KEY environment variable is not set.")
    return key


def fetch_series(series_id: str, limit: int = 36, units: str = None) -> dict:
    """Fetch observations for a FRED series. Returns a dict with metadata and observations."""
    params = {
        "series_id": series_id,
        "api_key": get_api_key(),
        "file_type": "json",
        "sort_order": "desc",
        "limit": limit,
    }
    if units:
        params["units"] = units
    response = requests.get(FRED_BASE_URL, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()
    return {
        "series_id": series_id,
        "observations": list(reversed(data["observations"])),
    }


def fetch_multi_series(series_ids: list[str] = None, months: int = 36) -> dict:
    """Fetch the last N months of data for multiple series. Returns multi_series_sample format."""
    if series_ids is None:
        series_ids = list(SERIES_META.keys())
    # CPIAUCSL returns raw index values — request pc1 (% change from year ago) instead
    UNITS_OVERRIDE = {"CPIAUCSL": "pc1"}

    result = {"series": {}}
    for sid in series_ids:
        data = fetch_series(sid, limit=months, units=UNITS_OVERRIDE.get(sid))
        meta = SERIES_META.get(sid, {"title": sid, "units": ""})
        result["series"][sid] = {
            "title": meta["title"],
            "units": meta["units"],
            "observations": data["observations"],
        }
    return result


def load_sample() -> dict:
    """Load offline sample data for demo use without a live API call."""
    with open(SAMPLE_DATA_PATH) as f:
        return json.load(f)


def load_multi_sample() -> dict:
    """Load offline multi-series sample data."""
    with open(MULTI_DATA_PATH) as f:
        return json.load(f)


def refresh_cache() -> bool:
    """Fetch latest 36 months from FRED and overwrite both local cache files.
    Returns True on success, False if FRED_API_KEY not set or request fails."""
    try:
        data = fetch_multi_series()
        MULTI_DATA_PATH.write_text(json.dumps(data, indent=2))
        unrate = data["series"]["UNRATE"]
        sample = {
            "series_id":    "UNRATE",
            "observations": unrate["observations"],
            "title":        unrate["title"],
            "units":        unrate["units"],
        }
        SAMPLE_DATA_PATH.write_text(json.dumps(sample, indent=2))
        return True
    except Exception:
        return False
