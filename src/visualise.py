"""Generate charts for economic data."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

OUTPUT_DIR = Path(__file__).parent.parent / "data"


def plot_series(df: pd.DataFrame, title: str, units: str, save: bool = True) -> str:
    """Plot the time series with an optional moving average. Returns the output file path."""
    fig, ax = plt.subplots(figsize=(10, 4))

    ax.plot(df.index, df["value"], label=title, linewidth=2)

    # Plot moving average if present
    ma_cols = [c for c in df.columns if c.startswith("ma_")]
    for col in ma_cols:
        window = col.split("_")[1]
        ax.plot(df.index, df[col], linestyle="--", label=f"{window}-Month Moving Average")

    ax.set_title(title)
    ax.set_ylabel(units)
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()

    output_path = OUTPUT_DIR / "chart.png"
    if save:
        fig.savefig(output_path, dpi=120)
        plt.close(fig)
        return str(output_path)

    plt.show()
    plt.close(fig)
    return ""


def plot_phillips_curve(
    unemployment: list[float],
    inflation: list[float],
    labels: list[str],
) -> str:
    """Scatter plot of inflation vs unemployment with regression line. Returns the output file path."""
    import numpy as np

    fig, ax = plt.subplots(figsize=(9, 5.5))
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#fafaf8")

    # Scatter points
    ax.scatter(unemployment, inflation, color="#c96442", s=80, zorder=3, label="Monthly observation")

    # Label each point with its month
    for x, y, lbl in zip(unemployment, inflation, labels):
        ax.annotate(
            lbl, (x, y),
            textcoords="offset points", xytext=(6, 4),
            fontsize=8, color="#9b958d",
        )

    # Regression line
    z = np.polyfit(unemployment, inflation, 1)
    x_line = np.linspace(min(unemployment) - 0.05, max(unemployment) + 0.05, 100)
    corr = round(np.corrcoef(unemployment, inflation)[0, 1], 3)
    ax.plot(x_line, np.poly1d(z)(x_line), color="#1a1816", linewidth=1.5,
            linestyle="--", alpha=0.6, label=f"Regression line  (r = {corr})")

    # Clear axis labels and title
    ax.set_xlabel("Unemployment Rate (%)", fontsize=11, color="#1a1816", labelpad=10)
    ax.set_ylabel("CPI Inflation Year-on-Year (%)", fontsize=11, color="#1a1816", labelpad=10)
    ax.set_title("Phillips Curve — Inflation vs Unemployment, 2023",
                 fontsize=13, color="#1a1816", pad=14, loc="left")

    ax.tick_params(colors="#6b6560", labelsize=10)
    for spine in ax.spines.values():
        spine.set_edgecolor("#e8e2d9")
    ax.grid(True, color="#e8e2d9", linewidth=0.8)
    ax.legend(frameon=True, edgecolor="#e8e2d9", fontsize=10)

    fig.tight_layout()
    output_path = OUTPUT_DIR / "phillips_curve.png"
    fig.savefig(output_path, dpi=150, facecolor=fig.get_facecolor(), bbox_inches="tight")
    plt.close(fig)
    return str(output_path)
