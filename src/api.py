"""Flask API — exposes analysis results as JSON endpoints."""

import json
import os
from pathlib import Path

import anthropic
import pandas as pd
from flask import Flask, jsonify, render_template, request, send_file

from analyse import moving_average, summary_stats, to_dataframe
from fetch import fetch_series, load_sample
from risk import latest_score, score_series

MULTI_PATH = Path(__file__).parent.parent / "data" / "multi_series_sample.json"


def load_multi_series():
    """Load and clean both UNRATE and CPIAUCSL into a joined DataFrame."""
    raw = json.loads(MULTI_PATH.read_text())["series"]

    def clean(observations, name):
        df = pd.DataFrame(observations)
        df["date"]  = pd.to_datetime(df["date"])
        df[name]    = pd.to_numeric(df["value"], errors="coerce")
        return df.set_index("date")[[name]].dropna()

    unrate = clean(raw["UNRATE"]["observations"],   "unemployment")
    cpi    = clean(raw["CPIAUCSL"]["observations"], "inflation")
    return unrate.join(cpi)

CHART_PATH   = Path(__file__).parent.parent / "data" / "chart.png"
PHILLIPS_PATH = Path(__file__).parent.parent / "data" / "phillips_curve.png"

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chart")
def chart():
    """Serve the latest generated chart image."""
    if not CHART_PATH.exists():
        return "Chart not yet generated. Run demo.py first.", 404
    return send_file(CHART_PATH, mimetype="image/png")


@app.route("/phillips")
def phillips():
    """Serve the Phillips Curve chart image."""
    if not PHILLIPS_PATH.exists():
        return "Phillips Curve chart not yet generated. Run visualise.py first.", 404
    return send_file(PHILLIPS_PATH, mimetype="image/png")


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/summary")
def summary():
    """Return summary stats using cached sample data."""
    data = load_sample()
    df = to_dataframe(data)
    stats = summary_stats(df)
    return jsonify({
        "series_id": data["series_id"],
        "title": data.get("title", ""),
        "units": data.get("units", ""),
        "stats": stats,
    })


@app.route("/series/<series_id>")
def series(series_id: str):
    """Fetch live data from FRED and return summary stats."""
    data = fetch_series(series_id)
    df = to_dataframe(data)
    df = moving_average(df)
    stats = summary_stats(df)
    return jsonify({"series_id": series_id, "stats": stats})


@app.route("/risk/latest")
def risk_latest():
    """Return the most recent risk score using cached sample data."""
    data = load_sample()
    df = to_dataframe(data)
    score = latest_score(df)
    return jsonify(score)


@app.route("/risk/history")
def risk_history():
    """Return all observations with their risk scores."""
    data = load_sample()
    df = to_dataframe(data)
    scored = score_series(df)
    history = [
        {"date": date.strftime("%Y-%m-%d"), "value": round(row["value"], 2), "risk": row["risk"]}
        for date, row in scored.iterrows()
    ]
    return jsonify({"series_id": data["series_id"], "history": history})


@app.route("/meta")
def meta():
    """Return data range and freshness info."""
    data = load_sample()
    df   = to_dataframe(data)
    first = df.index[0].strftime("%b %Y")
    last  = df.index[-1].strftime("%b %Y")
    # Year-over-year comparison
    latest_val = round(df["value"].iloc[-1], 2)
    yoy_val    = round(df["value"].iloc[-13], 2) if len(df) >= 13 else None
    yoy_change = round(latest_val - yoy_val, 2) if yoy_val else None
    return jsonify({
        "range":      f"{first} – {last}",
        "total":      len(df),
        "latest":     latest_val,
        "yoy":        yoy_val,
        "yoy_change": yoy_change,
        "yoy_direction": "up" if yoy_change and yoy_change > 0 else "down" if yoy_change and yoy_change < 0 else "flat",
    })


@app.route("/insight")
def insight():
    """Return a plain-English summary of the current economic situation."""
    data  = load_sample()
    df    = to_dataframe(data)
    stats = summary_stats(df)
    score = latest_score(df)

    first_val = round(df["value"].iloc[0], 1)
    last_val  = stats["latest"]
    direction = "risen" if stats["change"] > 0 else "fallen"
    change    = abs(stats["change"])

    # Trend: compare last 3 months vs prior 3 months
    recent = df["value"].iloc[-3:].mean()
    prior  = df["value"].iloc[-6:-3].mean()
    trend  = "trending up" if recent > prior else "trending down" if recent < prior else "stable"

    sentence = (
        f"Unemployment has {direction} from {first_val}% to {last_val}% "
        f"over the past 36 months — currently {change}pp {'higher' if stats['change'] > 0 else 'lower'} "
        f"than the start of the period. Risk is {score['risk']} and {trend}."
    )
    return jsonify({
        "sentence":  sentence,
        "risk":      score["risk"],
        "trend":     trend,
        "change":    stats["change"],
        "latest":    last_val,
        "as_of":     stats["latest_date"],
    })


@app.route("/risk/distribution")
def risk_distribution():
    """Return count of LOW/MEDIUM/HIGH months and percentage breakdown."""
    data = load_sample()
    df   = to_dataframe(data)
    scored = score_series(df)
    total  = len(scored)
    counts = scored["risk"].value_counts().to_dict()
    result = {}
    for level in ("LOW", "MEDIUM", "HIGH"):
        n = counts.get(level, 0)
        result[level] = {"count": n, "pct": round(n / total * 100, 1)}
    result["total"] = total
    return jsonify(result)


@app.route("/timeseries")
def timeseries():
    """Return unemployment observations with 3-month moving average for charting."""
    data = load_sample()
    df = to_dataframe(data)
    df = moving_average(df, window=3)
    result = [
        {
            "date":  date.strftime("%Y-%m-%d"),
            "value": round(row["value"], 2),
            "ma3":   round(row["ma_3"], 2) if not pd.isna(row["ma_3"]) else None,
        }
        for date, row in df.iterrows()
    ]
    return jsonify(result)


@app.route("/scatter")
def scatter():
    """Return aligned unemployment and inflation pairs for the Phillips Curve."""
    df = load_multi_series()
    result = [
        {
            "date":         date.strftime("%Y-%m"),
            "unemployment": round(row["unemployment"], 2),
            "inflation":    round(row["inflation"], 3),
        }
        for date, row in df.iterrows()
    ]
    return jsonify(result)


@app.route("/stats/full")
def stats_full():
    """Return extended descriptive statistics for both series."""
    df = load_multi_series()
    result = {}
    for col in df.columns:
        s = df[col]
        result[col] = {
            "count":  int(s.count()),
            "mean":   round(s.mean(), 3),
            "std":    round(s.std(), 3),
            "min":    round(s.min(), 3),
            "q1":     round(s.quantile(0.25), 3),
            "median": round(s.median(), 3),
            "q3":     round(s.quantile(0.75), 3),
            "max":    round(s.max(), 3),
        }
    return jsonify(result)


@app.route("/correlation")
def correlation():
    """Return the Pearson correlation between unemployment and inflation."""
    df = load_multi_series()
    corr = round(df["unemployment"].corr(df["inflation"]), 3)
    if corr < -0.5:
        interpretation = "Strong negative — as unemployment fell, inflation rose (Phillips Curve holds)"
    elif corr < 0:
        interpretation = "Weak negative — mild inverse relationship"
    elif corr < 0.5:
        interpretation = "Weak positive — little relationship between the two series"
    else:
        interpretation = "Strong positive — unemployment and inflation moved together"
    return jsonify({"correlation": corr, "interpretation": interpretation})


@app.route("/chat", methods=["POST"])
def chat():
    """Answer questions about the dashboard data using Claude."""
    body    = request.get_json(silent=True) or {}
    message = body.get("message", "").strip()
    history = body.get("history", [])

    if not message:
        return jsonify({"error": "message required"}), 400

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return jsonify({"error": "ANTHROPIC_API_KEY not configured on the server."}), 503

    # ── Build data context for the system prompt ──
    data   = load_sample()
    df     = to_dataframe(data)
    stats  = summary_stats(df)
    score  = latest_score(df)
    scored = score_series(df)

    total  = len(scored)
    counts = scored["risk"].value_counts().to_dict()
    dist   = {l: {"count": counts.get(l, 0), "pct": round(counts.get(l, 0) / total * 100, 1)}
              for l in ["LOW", "MEDIUM", "HIGH"]}

    multi_df = load_multi_series()
    corr     = round(multi_df["unemployment"].corr(multi_df["inflation"]), 3)

    latest_val = round(df["value"].iloc[-1], 2)
    yoy_val    = round(df["value"].iloc[-13], 2) if len(df) >= 13 else None
    yoy_change = round(latest_val - yoy_val, 2)  if yoy_val else None
    yoy_str    = (("+" if yoy_change > 0 else "") + str(yoy_change) + "pp") if yoy_change is not None else "N/A"

    recent = df["value"].iloc[-3:].mean()
    prior  = df["value"].iloc[-6:-3].mean()
    trend  = "trending up" if recent > prior else "trending down" if recent < prior else "stable"

    date_range = f"{df.index[0].strftime('%b %Y')} to {df.index[-1].strftime('%b %Y')}"

    system_prompt = f"""You are an economic analyst assistant embedded in a FinTech risk dashboard. \
Answer questions about the US unemployment data clearly and concisely. Keep replies to 2–4 sentences \
unless a longer answer genuinely helps. Use the data below — do not invent figures.

=== CURRENT DATA SNAPSHOT ===
Series:          Unemployment Rate (UNRATE), Federal Reserve FRED
Date range:      {date_range} ({len(df)} months)
Latest reading:  {stats['latest']}% as of {stats['latest_date']}
Risk level:      {score['risk']}  (LOW < 4% | MEDIUM 4–6% | HIGH > 6%)
36-month change: {("+" if stats["change"] > 0 else "") + str(stats["change"])}pp
Year-over-year:  {yoy_str}
Mean:            {stats['mean']}%   Min: {stats['min']}%   Max: {stats['max']}%
Trend (3-month): {trend}

Risk distribution over the period:
  LOW    {dist['LOW']['count']} months  ({dist['LOW']['pct']}%)
  MEDIUM {dist['MEDIUM']['count']} months  ({dist['MEDIUM']['pct']}%)
  HIGH   {dist['HIGH']['count']} months  ({dist['HIGH']['pct']}%)

Pearson correlation with CPI inflation (YoY): {corr}
  (negative = inverse relationship; classic Phillips Curve predicts r < 0)
"""

    messages = [*history, {"role": "user", "content": message}]

    client   = anthropic.Anthropic(api_key=api_key)
    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=512,
        system=system_prompt,
        messages=messages,
    )
    return jsonify({"response": response.content[0].text})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
