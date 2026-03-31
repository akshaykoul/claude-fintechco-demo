"""Fetch the latest 3 years of FRED data and update local cache files."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from fetch import (
    MULTI_DATA_PATH,
    SAMPLE_DATA_PATH,
    SERIES_META,
    fetch_multi_series,
    fetch_series,
)

MONTHS = 36


def refresh():
    print(f"Fetching last {MONTHS} months from FRED...\n")

    # Update sample.json (UNRATE only — used by risk scoring)
    unrate = fetch_series("UNRATE", limit=MONTHS)
    unrate["title"] = SERIES_META["UNRATE"]["title"]
    unrate["units"] = SERIES_META["UNRATE"]["units"]
    SAMPLE_DATA_PATH.write_text(json.dumps(unrate, indent=2))
    print(f"  UNRATE:   {len(unrate['observations'])} observations saved to {SAMPLE_DATA_PATH.name}")

    # Update multi_series_sample.json (all three series)
    multi = fetch_multi_series(months=MONTHS)
    MULTI_DATA_PATH.write_text(json.dumps(multi, indent=2))
    for sid, s in multi["series"].items():
        print(f"  {sid:<10} {len(s['observations'])} observations — latest: {s['observations'][-1]}")

    print(f"\nCache updated. Date range: "
          f"{unrate['observations'][0]['date']} → {unrate['observations'][-1]['date']}")


if __name__ == "__main__":
    refresh()
