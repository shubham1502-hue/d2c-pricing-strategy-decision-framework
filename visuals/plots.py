"""Regenerate correctly labeled charts from the cohort model."""
from pathlib import Path
import sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from analysis.unit_economics import analyze, DATA

s, c = analyze(pd.read_csv(DATA))
out = ROOT / "outputs"
out.mkdir(exist_ok=True)
for price, g in c.groupby("price_inr"):
    plt.plot(g["month"], g["paid_cohort_retention"], label=f"INR {price}")
plt.title("Paid-cohort retention")
plt.xlabel("Month")
plt.ylabel("Share of initial buyers active")
plt.legend()
plt.savefig(out / "paid_cohort_retention.png")
plt.close()
s.set_index("price_inr")["revenue_per_buyer_12m_inr"].plot.bar(title="12-month revenue per converted buyer")
plt.ylabel("INR")
plt.tight_layout()
plt.savefig(out / "revenue_per_buyer.png")
plt.close()
s.set_index("price_inr")["net_contribution_per_1000_prospects_inr"].plot.bar(title="Modeled net contribution per 1,000 prospects")
plt.ylabel("INR")
plt.tight_layout()
plt.savefig(out / "net_contribution.png")
plt.close()
