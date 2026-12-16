import unittest
import pandas as pd
from analysis.unit_economics import analyze, DATA


class PricingTests(unittest.TestCase):
    def setUp(self):
        self.data = pd.read_csv(DATA)

    def test_sample(self):
        s, c = analyze(self.data)
        s = s.set_index("price_inr")
        self.assertEqual(s.loc[699, "buyers"], 24)
        self.assertEqual(s.loc[999, "buyers"], 14)
        self.assertEqual(s.loc[699, "revenue_12m_inr"], 98559)
        self.assertEqual(s.loc[999, "revenue_12m_inr"], 72927)
        self.assertAlmostEqual(s.loc[699, "revenue_per_buyer_12m_inr"], 98559 / 24)
        self.assertAlmostEqual(s.loc[699, "modeled_cac_inr"], 246 * 30 / 24)
        self.assertEqual(c.query("month == 1")["paid_cohort_retention"].tolist(), [1., 1.])

    def test_invalid_history(self):
        d = self.data.copy()
        d.loc[d.index[0], "retained"] = 2
        with self.assertRaises(ValueError):
            analyze(d)

    def test_duplicate_and_bad_assumption(self):
        with self.assertRaises(ValueError):
            analyze(pd.concat([self.data, self.data.iloc[:1]]))
        with self.assertRaises(ValueError):
            analyze(self.data, 1.1)

    def test_zero_conversion_and_no_payback(self):
        d = self.data.copy()
        d[["converted", "retained", "churned"]] = 0
        s, _ = analyze(d)
        self.assertTrue(s["modeled_cac_inr"].isna().all())
        self.assertTrue(s["contribution_payback_month"].isna().all())
        self.assertTrue((s["net_contribution_per_1000_prospects_inr"] == -30000).all())

    def test_fractional_prices_keep_distinct_cohorts(self):
        data = self.data.copy()
        data["price"] = data["price"].map({699: 699.25, 999: 699.75})
        summary, curves = analyze(data)
        self.assertEqual(summary.price_inr.tolist(), [699.25, 699.75])
        self.assertEqual(curves.groupby("price_inr").size().tolist(), [12, 12])
        self.assertAlmostEqual(summary.iloc[0].revenue_12m_inr, 699.25 * 141)

    def test_normalized_contribution_and_cost_stress(self):
        base, _ = analyze(self.data)
        stress, _ = analyze(self.data, .50, 100)
        metric = "net_contribution_per_1000_prospects_inr"
        self.assertAlmostEqual(base.iloc[0][metric], 1000 * (98_559 * .70 / 246 - 30))
        self.assertAlmostEqual(stress.iloc[1][metric], 1000 * (72_927 * .50 / 254 - 100))
        self.assertEqual(stress.contribution_payback_month.tolist(), [3, 4])
