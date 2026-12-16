"""Generate sample charts. Use --refresh for the tracked README images."""
import argparse
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter, StrMethodFormatter
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from analysis.unit_economics import analyze, DATA

INK = "#172f48"
COLORS = ["#00796d", "#445a9f"]
MUTED = "#485e70"


def canvas(title, note):
    fig, ax = plt.subplots(figsize=(8.2, 4.25))
    fig.subplots_adjust(left=.16, right=.93, top=.73, bottom=.20)
    fig.text(.045, .90, "SYNTHETIC COHORT     /     12 MONTHS", color=MUTED, size=9, weight="bold")
    fig.text(.045, .80, title, color=INK, size=16, weight="bold")
    fig.text(.045, .053, note, color=MUTED, size=9)
    ax.spines[:].set_visible(False)
    ax.tick_params(axis="both", colors=MUTED, length=0, pad=8)
    ax.set_axisbelow(True)
    return fig, ax


def labels(summary):
    return [f"INR {price:g}" for price in summary.price_inr]


def main(refresh=False):
    summary, curves = analyze(pd.read_csv(DATA))
    out = ROOT / "outputs"
    out.mkdir(exist_ok=True)

    def save(fig, filename, tracked):
        fig.savefig(out / filename, dpi=150, facecolor="white")
        if refresh:
            (ROOT / tracked).write_bytes((out / filename).read_bytes())
        plt.close(fig)

    fig, ax = canvas("How many initial buyers remain active?",
                     "Each line starts with converted buyers only. Churn takes effect after the billed month.")
    for i, (price, group) in enumerate(curves.groupby("price_inr")):
        buyers = summary.loc[summary.price_inr == price, "buyers"].iloc[0]
        ax.plot(group.month, group.paid_cohort_retention, label=f"INR {price:g}   (n={buyers})",
                color=COLORS[i % 2], lw=2.5, marker=("o", "s")[i % 2], markersize=5)
    ax.grid(axis="y", color="#d8e1e7")
    ax.set_ylim(0, 1.05)
    ax.set_xticks(range(1, 13))
    ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.set_xlabel("Billed month", color=MUTED)
    ax.legend(frameon=False, fontsize=9, loc="lower left")
    save(fig, "paid_cohort_retention.png", "retention_curve.png")

    for metric, title, note, filename, tracked in [
        ("revenue_per_buyer_12m_inr", "Revenue per converted buyer",
         "INR per initial buyer over 12 months. Excludes prospects who never converted.",
         "revenue_per_buyer.png", "ltv_comparison.png"),
        ("net_contribution_per_1000_prospects_inr", "Net contribution per 1,000 prospects",
         "INR over 12 months at a 70% contribution margin and INR 30 per prospect. Excludes fixed costs.",
         "net_contribution.png", "revenue_comparison.png"),
    ]:
        fig, ax = canvas(title, note)
        vals = summary[metric]
        bars = ax.barh(labels(summary), vals, color=COLORS, height=.53)
        ax.invert_yaxis()
        ax.grid(axis="x", color="#d8e1e7")
        ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        ax.margins(x=.26)
        ax.bar_label(bars, labels=[f"{v:,.0f}" if pd.notna(v) else "N/A" for v in vals],
                     padding=8, weight="bold", color=INK)
        save(fig, filename, tracked)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="Refresh tracked charts for the sample.")
    main(parser.parse_args().refresh)
