"""End-to-end demo: fetch → analyse → visualise."""

import sys
from pathlib import Path

# Allow running from the src/ directory
sys.path.insert(0, str(Path(__file__).parent))

from analyse import moving_average, summary_stats, to_dataframe
from fetch import fetch_series, load_sample
from risk import latest_score, score_series
from visualise import plot_series


def run(series_id: str = None, offline: bool = False):
    # Step 1: Acquire data
    if offline or not series_id:
        print("Loading sample data (offline mode)...")
        data = load_sample()
    else:
        print(f"Fetching {series_id} from FRED...")
        data = fetch_series(series_id)

    title = data.get("title", data["series_id"])
    units = data.get("units", "Value")

    # Step 2: Analyse
    df = to_dataframe(data)
    df = moving_average(df, window=3)
    stats = summary_stats(df)

    print(f"\n--- {title} ---")
    for k, v in stats.items():
        print(f"  {k}: {v}")

    # Step 3: Risk scoring
    scored = score_series(df)
    print("\n--- Risk Scores ---")
    print(f"  {'Date':<14} {'Value':>6}  Risk")
    print(f"  {'-'*14} {'-'*6}  ----")
    for date, row in scored.iterrows():
        print(f"  {date.strftime('%Y-%m-%d'):<14} {row['value']:>6.1f}  {row['risk']}")

    current = latest_score(df)
    print(f"\n  Current risk: {current['risk']} ({current['value']}% on {current['date']})")

    # Step 4: Visualise
    path = plot_series(df, title=title, units=units)
    if path:
        print(f"\nChart saved to: {path}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="FinTechCo FRED Demo")
    parser.add_argument("--series", default=None, help="FRED series ID (e.g. UNRATE)")
    parser.add_argument("--offline", action="store_true", help="Use sample data, no API call")
    args = parser.parse_args()

    run(series_id=args.series, offline=args.offline)
