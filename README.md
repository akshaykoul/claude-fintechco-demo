# FinTechCo Economic Risk Dashboard

A FinTech demo built with Claude Code — showing the full pipeline from raw data ingestion to a production-style web service with an AI chat interface.

## What it does

Fetches 36 months of US economic data from the Federal Reserve (FRED), runs risk analysis, and serves an interactive dashboard:

- **Risk scoring** — classifies current unemployment as LOW / MEDIUM / HIGH
- **Trend analysis** — 3-month moving average, year-over-year comparison
- **Phillips Curve** — scatter plot of inflation vs unemployment with Pearson correlation
- **AI chat** — ask natural-language questions about the data, powered by Claude

## Stack

| Layer | Tech |
|-------|------|
| Data | FRED API (UNRATE, CPIAUCSL, FEDFUNDS) |
| Analysis | Python · pandas · matplotlib |
| Backend | Flask · Anthropic SDK |
| Frontend | Vanilla JS · Chart.js · IBM Plex · Instrument Serif |

## Quick start

```bash
# 1. Install dependencies
pip3 install -r requirements.txt

# 2. Start the dashboard
FRED_API_KEY=fe5e52752facfa205424b1aa90c52c39 \
ANTHROPIC_API_KEY=<your-key> \
python3 src/api.py

# 3. Open http://127.0.0.1:5000
```

## Refresh live data

```bash
FRED_API_KEY=fe5e52752facfa205424b1aa90c52c39 python3 src/refresh_data.py
```

## Run tests

```bash
pytest tests/
```

## Project layout

```
src/
  fetch.py              FRED API client + cache
  analyse.py            Summary stats, moving average
  risk.py               LOW / MEDIUM / HIGH classification
  visualise.py          Matplotlib charts
  api.py                Flask endpoints + Claude chat
  refresh_data.py       Update local data cache
  templates/
    index.html          Dashboard UI
data/
  sample.json                   Cached unemployment data
  multi_series_sample.json      Cached multi-series data
tests/
demo.ipynb            Step-by-step Jupyter walkthrough
```

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Dashboard UI |
| GET | `/insight` | Plain-English summary + risk + trend |
| GET | `/risk/latest` | Current risk level, value, date |
| GET | `/risk/history` | All months with risk classification |
| GET | `/risk/distribution` | LOW/MEDIUM/HIGH counts + % |
| GET | `/summary` | Summary stats for UNRATE |
| GET | `/meta` | Data range, total months, YoY |
| GET | `/timeseries` | UNRATE + 3-month MA |
| GET | `/scatter` | Unemployment + inflation pairs |
| GET | `/stats/full` | Full descriptive stats (both series) |
| GET | `/correlation` | Pearson r + interpretation |
| POST | `/chat` | AI Q&A — `{"message":"...","history":[...]}` |

---

*Built with [Claude Code](https://claude.ai/claude-code)*
