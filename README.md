# D2C Pricing Strategy Decision Framework

Independent synthetic subscription pricing case: should a business test a lower monthly price? The simulated cohort assigns 500 prospects to INR 699 or INR 999, with conversion and churn probabilities deliberately set by the generator. This is not market evidence, a causal experiment or an employer project.

## Decision and evidence

The checked-in [summary](pricing_strategy_summary.csv) reports twelve months of modeled results. Compare equal prospect counts (and, under equal cost per prospect, equal acquisition budgets), not just the raw revenue totals of differently sized groups. The sample contains 24 buyers out of 246 prospects at INR 699 and 14 out of 254 at INR 999.

| Metric | Definition |
| --- | --- |
| Conversion | Initial buyers / assigned prospects |
| Paid-cohort retention | Active billed buyers in month / initial converted buyers |
| 12-month revenue per buyer | Billed subscription revenue / initial converted buyers |
| Contribution per buyer | 12-month revenue per buyer times assumed contribution margin |
| Modeled CAC | Prospect acquisition spend / converted buyers |
| Contribution payback | First billed month cumulative contribution covers cohort acquisition spend |
| Net contribution per 1,000 prospects | 1,000 times (contribution per prospect minus prospect cost) |

The default assumes a 70% variable contribution margin and INR 30 per assigned prospect, identical across both price points. These are illustrative inputs, not measured costs. The data records a billed active month before churn takes effect. No lifetime extrapolation, refunds, fixed costs, taxes, cash timing or acquisition-channel attribution is modeled. Zero buyers or unachieved payback yield missing metrics.

## Why the denominator changes the decision

The INR 999 cohort generates more revenue per buyer (INR 5,209 versus INR 4,107). The INR 699 cohort converts more prospects, so it leads on modeled net contribution per 1,000 prospects (INR 250,452 versus INR 170,980). At 50% margin and INR 100 per prospect, the respective results fall to INR 100,323 and INR 43,557. These are scenarios using the same synthetic cohort.

![Modeled contribution per 1,000 assigned prospects at the default margin and acquisition cost](revenue_comparison.png)

![Twelve-month revenue per converted buyer, excluding nonbuyers](ltv_comparison.png)

![Retention among 24 and 14 initial buyers over twelve billed months](retention_curve.png)

## Recommendation

The lower price is the better candidate for a controlled test under the supplied assumptions. It is not a recommendation to roll out a discount: conversion and retention advantages were built into the synthetic generator. Test price assignment among eligible prospects, track contribution per assigned prospect, and monitor customer experience and cohort maturity. Require positive incremental contribution after acquisition costs before scaling. The break-even prospect cost indicates the acquisition cost ceiling at each price under the modeled assumptions.

## Reproduce

```sh
python -m pip install -r requirements.txt
python analysis/unit_economics.py
python analysis/unit_economics.py --margin 0.5 --prospect-cost 100 --output /tmp/pricing-stress.csv
python -m unittest discover -s tests -v
python visuals/plots.py
```

Use the tracked dataset for the published result. The plot command writes current charts to `outputs/`. Run `python visuals/plots.py --refresh` to also update the tracked images. Their filenames are retained for existing links. The legacy `ltv_comparison.png` path now shows 12-month revenue per buyer. The model makes no lifetime projection. Keep customer data out of public forks.

Related work: [D2C marginal acquisition model](https://github.com/shubham1502-hue/dorje-teas-d2c-revenue-growth-os) and [SaaS financial model](https://github.com/shubham1502-hue/edtech-saas-financial-model).
