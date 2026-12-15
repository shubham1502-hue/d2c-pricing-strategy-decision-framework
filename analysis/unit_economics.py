"""Compare finite-horizon subscription pricing economics using synthetic cohorts."""
from __future__ import annotations

import argparse
import math
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/subscription_data.csv"
REQUIRED = {"user_id", "month", "price", "converted", "churned", "retained"}


def analyze(df, contribution_margin=.70, prospect_cost=30.0):
    if not math.isfinite(contribution_margin) or not 0 <= contribution_margin <= 1:
        raise ValueError("Contribution margin must be in [0, 1].")
    if not math.isfinite(prospect_cost) or prospect_cost < 0:
        raise ValueError("Prospect cost must be finite and nonnegative.")
    if not REQUIRED.issubset(df.columns) or df.empty:
        raise ValueError("Missing columns or empty cohort.")
    df = df.copy()
    if df["user_id"].isna().any() or df.duplicated(["user_id", "month"]).any():
        raise ValueError("Expected unique user-month grain.")
    for name in ("month", "price", "converted", "churned", "retained"):
        df[name] = pd.to_numeric(df[name], errors="coerce")
        if not df[name].map(math.isfinite).all():
            raise ValueError("Non-finite numeric field.")
    if (df["price"] <= 0).any() or not df[["converted", "churned", "retained"]].isin([0, 1]).all().all():
        raise ValueError("Invalid prices or flags.")
    for _, g in df.sort_values("month").groupby("user_id"):
        if g["month"].tolist() != list(range(1, 13)) or g["price"].nunique() != 1:
            raise ValueError("Each user needs twelve months at one assigned price.")
        active = g["retained"].tolist()
        converted = g["converted"].tolist()
        churned = g["churned"].tolist()
        if any(converted[1:]) or active[0] != converted[0] or any(
            active[i+1] != active[i] * (1-churned[i]) for i in range(11)
        ) or any(c > a for c, a in zip(churned, active)):
            raise ValueError("Inconsistent conversion, retention or churn history.")
    records = []
    curves = []
    for price, g in df.groupby("price"):
        prospects = g["user_id"].nunique()
        buyers = int(g["converted"].sum())
        monthly = g.groupby("month")["retained"].sum()
        revenue = float(monthly.sum() * price)
        contribution = revenue * contribution_margin
        cac = prospects * prospect_cost / buyers if buyers else None
        per_buyer = revenue / buyers if buyers else None
        contribution_per_buyer = contribution / buyers if buyers else None
        payback = next((int(m) for m, value in (monthly.cumsum() * price * contribution_margin).items()
                        if value >= prospects * prospect_cost), None) if buyers else None
        records.append({
            "price_inr": int(price), "prospects": prospects, "buyers": buyers,
            "conversion_rate": buyers / prospects, "paid_user_months": int(monthly.sum()),
            "revenue_12m_inr": revenue, "revenue_per_prospect_inr": revenue / prospects,
            "revenue_per_buyer_12m_inr": per_buyer,
            "contribution_per_buyer_12m_inr": contribution_per_buyer,
            "modeled_cac_inr": cac, "contribution_payback_month": payback,
            "net_contribution_per_1000_prospects_inr": 1000 * (contribution / prospects - prospect_cost),
            "break_even_prospect_cost_inr": contribution / prospects,
        })
        for m, count in monthly.items():
            curves.append({"price_inr": int(price), "month": int(m),
                           "paid_cohort_retention": count / buyers if buyers else None})
    return pd.DataFrame(records), pd.DataFrame(curves)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", type=Path, default=DATA)
    p.add_argument("--margin", type=float, default=.70)
    p.add_argument("--prospect-cost", type=float, default=30.0)
    p.add_argument("--output", type=Path, default=ROOT / "pricing_strategy_summary.csv")
    args = p.parse_args()
    summary, _ = analyze(pd.read_csv(args.input), args.margin, args.prospect_cost)
    summary.to_csv(args.output, index=False, float_format="%.6f")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
