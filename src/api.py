"""Flask API — exposes analysis results as JSON endpoints."""

import json
import os
import threading
from pathlib import Path

import anthropic
import pandas as pd
from flask import Flask, jsonify, render_template, request, send_file

from analyse import load_multi_series, momentum, moving_average, summary_stats, to_dataframe, volatility
from fetch import fetch_series, load_sample, refresh_cache
from risk import composite_score, detect_trend, latest_score, score_series, score_with_trend

CHART_PATH    = Path(__file__).parent.parent / "data" / "chart.png"
PHILLIPS_PATH = Path(__file__).parent.parent / "data" / "phillips_curve.png"

app = Flask(__name__)

# ── Refresh cached data in the background at startup ──
def _startup_refresh() -> None:
    refresh_cache()

if os.environ.get("FRED_API_KEY"):
    threading.Thread(target=_startup_refresh, daemon=True).start()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chart")
def chart():
    if not CHART_PATH.exists():
        return "Chart not yet generated. Run demo.py first.", 404
    return send_file(CHART_PATH, mimetype="image/png")


@app.route("/phillips")
def phillips():
    if not PHILLIPS_PATH.exists():
        return "Phillips Curve chart not yet generated. Run visualise.py first.", 404
    return send_file(PHILLIPS_PATH, mimetype="image/png")


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/summary")
def summary():
    data  = load_sample()
    df    = to_dataframe(data)
    stats = summary_stats(df)
    return jsonify({
        "series_id": data["series_id"],
        "title":     data.get("title", ""),
        "units":     data.get("units", ""),
        "stats":     stats,
    })


@app.route("/series/<series_id>")
def series(series_id: str):
    data  = fetch_series(series_id)
    df    = to_dataframe(data)
    df    = moving_average(df)
    stats = summary_stats(df)
    return jsonify({"series_id": series_id, "stats": stats})


@app.route("/risk/latest")
def risk_latest():
    data  = load_sample()
    df    = to_dataframe(data)
    score = latest_score(df)
    return jsonify(score)


@app.route("/risk/history")
def risk_history():
    data   = load_sample()
    df     = to_dataframe(data)
    scored = score_series(df)
    history = [
        {"date": date.strftime("%Y-%m-%d"), "value": round(row["value"], 2), "risk": row["risk"]}
        for date, row in scored.iterrows()
    ]
    return jsonify({"series_id": data["series_id"], "history": history})


@app.route("/meta")
def meta():
    data  = load_sample()
    df    = to_dataframe(data)
    first = df.index[0].strftime("%b %Y")
    last  = df.index[-1].strftime("%b %Y")
    latest_val = round(df["value"].iloc[-1], 2)
    yoy_val    = round(df["value"].iloc[-13], 2) if len(df) >= 13 else None
    yoy_change = round(latest_val - yoy_val, 2)  if yoy_val else None
    return jsonify({
        "range":         f"{first} – {last}",
        "total":         len(df),
        "latest":        latest_val,
        "yoy":           yoy_val,
        "yoy_change":    yoy_change,
        "yoy_direction": "up" if yoy_change and yoy_change > 0 else "down" if yoy_change and yoy_change < 0 else "flat",
    })


@app.route("/insight")
def insight():
    data  = load_sample()
    df    = to_dataframe(data)
    stats = summary_stats(df)
    score = latest_score(df)

    first_val = round(df["value"].iloc[0], 1)
    last_val  = stats["latest"]
    direction = "risen" if stats["change"] > 0 else "fallen"
    change    = abs(stats["change"])

    trend_word = score["trend"]
    sentence = (
        f"Unemployment has {direction} from {first_val}% to {last_val}% "
        f"over the past 36 months — currently {change}pp {'higher' if stats['change'] > 0 else 'lower'} "
        f"than the start of the period. Risk is {score['risk']} and {trend_word}."
    )
    return jsonify({
        "sentence":   sentence,
        "risk":       score["risk"],
        "trend":      trend_word,
        "trend_risk": score["trend_risk"],
        "composite":  score["composite"],
        "momentum":   score["momentum_3m"],
        "change":     stats["change"],
        "latest":     last_val,
        "as_of":      stats["latest_date"],
    })


@app.route("/risk/distribution")
def risk_distribution():
    data   = load_sample()
    df     = to_dataframe(data)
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
    data = load_sample()
    df   = to_dataframe(data)
    df   = moving_average(df, window=3)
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


@app.route("/regression")
def regression():
    """OLS regression for the Phillips Curve (inflation ~ unemployment)."""
    df = load_multi_series()
    x  = df["unemployment"]
    y  = df["inflation"]
    n  = len(df)

    slope     = (n * (x * y).sum() - x.sum() * y.sum()) / (n * (x ** 2).sum() - x.sum() ** 2)
    intercept = (y.sum() - slope * x.sum()) / n
    y_pred    = slope * x + intercept
    ss_res    = ((y - y_pred) ** 2).sum()
    ss_tot    = ((y - y.mean()) ** 2).sum()
    r_squared = round(1 - ss_res / ss_tot, 4) if ss_tot != 0 else 0.0

    return jsonify({
        "slope":     round(float(slope), 4),
        "intercept": round(float(intercept), 4),
        "r_squared": float(r_squared),
        "x_min":     round(float(x.min()), 2),
        "x_max":     round(float(x.max()), 2),
        "n":         n,
    })


@app.route("/stats/full")
def stats_full():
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
    df   = load_multi_series()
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
    date_range = f"{df.index[0].strftime('%b %Y')} to {df.index[-1].strftime('%b %Y')}"

    system_prompt = f"""You are an economic analyst assistant embedded in a FinTech risk dashboard. \
Answer questions about the US unemployment data clearly and concisely. Keep replies to 2-4 sentences \
unless a longer answer genuinely helps. Use the data below — do not invent figures.

=== CURRENT DATA SNAPSHOT ===
Series:              Unemployment Rate (UNRATE), Federal Reserve FRED
Date range:          {date_range} ({len(df)} months)
Latest reading:      {stats['latest']}% as of {stats['latest_date']}
Risk level:          {score['risk']}  (LOW < 4% | MEDIUM 4-6% | HIGH > 6%)
Trend-adjusted risk: {score['trend_risk']} (accounts for direction of movement)
Composite score:     {score['composite']}/100 (0=very safe, 100=extreme risk)
36-month change:     {("+" if stats["change"] > 0 else "") + str(stats["change"])}pp
Year-over-year:      {yoy_str}
3-month momentum:    {("+" if score["momentum_3m"] > 0 else "") + str(score["momentum_3m"])}pp
12-month volatility: {score["volatility_12m"]}pp std dev
Mean:                {stats['mean']}%   Median: {stats['median']}%   Std Dev: {stats['std']}
Min:                 {stats['min']}%   Max: {stats['max']}%
Trend direction:     {score['trend']}

Risk distribution over the period:
  LOW    {dist['LOW']['count']} months ({dist['LOW']['pct']}%)
  MEDIUM {dist['MEDIUM']['count']} months ({dist['MEDIUM']['pct']}%)
  HIGH   {dist['HIGH']['count']} months ({dist['HIGH']['pct']}%)

Pearson correlation with CPI inflation (YoY): {corr}
  (negative = inverse relationship; Phillips Curve predicts r < 0)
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
