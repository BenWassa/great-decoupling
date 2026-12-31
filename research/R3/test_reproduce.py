"""Unit tests for formulas and golden values. Run: python3 -m unittest discover -s research/R3"""
import csv
import datetime as dt
import math
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reproduce as R


class Formulas(unittest.TestCase):
    def test_imputed_share(self):
        self.assertAlmostEqual(R.imputed_share(50, 10, 100, 0.0), 50)
        self.assertAlmostEqual(R.imputed_share(50, 10, 100, 1.0), 60)
        self.assertAlmostEqual(R.imputed_share(50, 10, 100, 0.5), 55)

    def test_rule_economy_is_the_fixed_point(self):
        """Giving proprietors the labor share of the rest must return that same share."""
        c, gdi, tax, pi = 50.0, 100.0, 8.0, 12.0
        f = R.rule_economy(c, gdi, tax, pi)
        self.assertAlmostEqual((c + f * pi) / (gdi - tax), f)

    def test_rule_corporate(self):
        self.assertAlmostEqual(R.rule_corporate(70, 110, 10), 0.7)

    def test_minimum_wage_is_day_weighted(self):
        steps = [(dt.date(2008, 7, 24), 6.55), (dt.date(2009, 7, 24), 7.25)]
        self.assertAlmostEqual(R.yearly_wage(steps, 2009), (204 * 6.55 + 161 * 7.25) / 365)
        self.assertAlmostEqual(R.yearly_wage(steps, 2010), 7.25)

    def test_quarters_need_all_four(self):
        q = {f"2000-{m}-01": 1.0 for m in ("01", "04", "07")}
        self.assertEqual(R.q_to_annual(q), {})
        q["2000-10-01"] = 5.0
        self.assertEqual(R.q_to_annual(q), {2000: 2.0})

    def test_flat_tail_and_flat_start(self):
        self.assertEqual(R.drop_flat_tail({1: 1.0, 2: 2.0, 3: 2.0, 4: 2.0}), {1: 1.0, 2: 2.0})
        self.assertEqual(R.usable_start({1: 1.0, 2: 1.0, 3: 2.0}), 2)
        self.assertEqual(R.usable_start({1: 1.0, 2: 3.0}), 1)

    def test_straight_line_detection(self):
        ser = {y: 10.0 + 2 * (y - 2000) for y in range(2000, 2006)}
        ser.update({2006: 27.0, 2007: 21.0})
        runs = R.straight_line_runs(ser)
        self.assertEqual((runs[0][0], runs[0][1]), (2000, 2005))

    def test_mean_over_needs_every_year(self):
        self.assertAlmostEqual(R.mean_over({1: 1.0, 2: 2.0, 3: 6.0}, 1, 3), 3.0)
        self.assertIsNone(R.mean_over({1: 1.0, 3: 6.0}, 1, 3))


class Statistics(unittest.TestCase):
    def test_slope_of_a_line(self):
        x = list(range(20))
        b, se, _, n = R.ols_hac(x, [3 + 0.5 * v for v in x])
        self.assertAlmostEqual(b, 0.5)
        self.assertAlmostEqual(se, 0.0)
        self.assertEqual(n, 20)

    def test_zero_lags_is_white(self):
        x, y = [0, 1, 2, 3, 4], [1.0, 0.0, 2.0, 1.0, 4.0]
        b, se, _, n = R.ols_hac(x, y, 0)
        mx, my = 2.0, 1.6
        self.assertAlmostEqual(b, 0.7)
        e = [v - my - b * (u - mx) for u, v in zip(x, y)]
        want = math.sqrt(n / (n - 2) * sum(((u - mx) * w) ** 2 for u, w in zip(x, e))) / 10
        self.assertAlmostEqual(se, want)

    def test_hac_is_wider_when_errors_persist(self):
        rng = random.Random(1)
        e, y = 0.0, []
        for _ in range(200):
            e = 0.8 * e + rng.gauss(0, 1)
            y.append(e)
        x = list(range(200))
        self.assertGreater(R.ols_hac(x, y, 12)[1], 1.5 * R.ols_hac(x, y, 0)[1])

    def test_kink_scan_finds_a_built_in_kink(self):
        ser = {y: (y - 1950 if y <= 1980 else 30 - 2 * (y - 1980)) for y in range(1950, 2011)}
        best = min(R.kink_scan(ser), key=lambda z: z[1])
        self.assertEqual(best[0], 1980)

    def test_p_value(self):
        self.assertAlmostEqual(R.p_two_sided(1.959964), 0.05, places=5)

    def test_correlation(self):
        self.assertAlmostEqual(R.corr([1, 2, 3], [2, 4, 6]), 1.0)


def golden(name, key, column):
    with (R.OUT / name).open(encoding="utf-8", newline="") as h:
        for x in csv.DictReader(h):
            if all(x[k] == v for k, v in key.items()):
                return float(x[column])
    raise KeyError(key)


class Golden(unittest.TestCase):
    """Values worked out by hand from printed source figures."""

    def test_compensation_share_2025(self):
        raw = lambda s: R.fred(s)[2025]
        self.assertAlmostEqual(golden("labor_share_annual.csv", {"year": "2025"}, "comp_gdi"),
                               100 * raw("GDICOMPA") / raw("GDIA"), places=3)

    def test_headlines(self):
        for name, key, col, want in (
                ("labor_share_annual.csv", {"year": "2000"}, "bls_nfb_all", 63.075),
                ("labor_share_annual.csv", {"year": "2025"}, "nfc_gva", 55.995),
                ("labor_share_annual.csv", {"year": "1948"}, "nfc_nva", 67.845),
                ("income_concentration.csv", {"year": "1979"}, "wid_top1_pretax", 10.86),
                ("income_concentration.csv", {"year": "2019"}, "as25_top1_aftertax", 9.2),
                ("ceo_pay_ratios.csv", {"year": "2000"}, "epi_granted", 393.0),
                ("institutions_annual.csv", {"year": "1983"}, "union_cps_all", 20.1),
                ("peer_context.csv", {"country": "CAN", "measure": "pwt_labor_share", "year": "2022"}, "value", 62.82)):
            self.assertAlmostEqual(golden(name, key, col), want, places=2, msg=f"{name} {key} {col}")

    def test_pinned_ceo_wealth_and_top_shares(self):
        """CEO ratios were read on two EPI pages. The rest pin the current extracts. A changed value fails
        here even if hashes and outputs are refreshed together."""
        for year, realized, granted in ((1965, 20.6, 15.3), (1989, 60.1, 44.6), (2000, 379.6, 393.0),
                                        (2007, 328.1, 241.8), (2019, 311.7, 229.3), (2021, 407.8, 272.8),
                                        (2025, 324.7, 246.9)):
            self.assertAlmostEqual(golden("ceo_pay_ratios.csv", {"year": str(year)}, "epi_realized"), realized)
            self.assertAlmostEqual(golden("ceo_pay_ratios.csv", {"year": str(year)}, "epi_granted"), granted)
        for year, col, want in ((1998, "dfa_top1", 27.32), (2016, "dfa_top1", 30.55), (2025, "dfa_top1", 28.23),
                                (2016, "wid_top1", 35.50), (2016, "scf_bulletin_top1", 39.0)):
            self.assertAlmostEqual(golden("wealth_shares.csv", {"year": str(year)}, col), want, msg=f"{year} {col}")
        for year, col, want in ((2019, "wid_top1_pretax", 19.04), (1979, "as25_top1_pretax", 9.4),
                                (2019, "as25_top1_pretax", 14.3), (2019, "cbo_top1_before", 15.9),
                                (2019, "wid_top1_posttax", 15.11)):
            self.assertAlmostEqual(golden("income_concentration.csv", {"year": str(year)}, col), want,
                                   places=2, msg=f"{year} {col}")

    def test_investment_gross_against_net(self):
        early, late = {"from": "1960", "to": "1981"}, {"from": "1983", "to": "2025"}
        for col, a, b in (("nonres_gross", 11.85, 13.06), ("nonres_net", 4.19, 3.03),
                          ("business_gross", 13.12, 13.21), ("business_net", 5.26, 3.24),
                          ("nfc_gross", 9.35, 9.77), ("nfc_net", 3.71, 2.50)):
            for key, want in ((early, a), (late, b)):
                self.assertAlmostEqual(golden("investment_periods.csv", key, col + "_pct_gdp"), want, msg=col)
        self.assertAlmostEqual(golden("investment_annual.csv", {"year": "2025"}, "nonres_net"),
                               100 * (4365.920 - 3388.365) / R.fred("GDPA")[2025], places=2)

    def test_peer_labor_share(self):
        for start, usa, fra, jpn in (("1980", -3.25, -7.37, -3.58), ("2000", -4.53, 0.16, 0.02)):
            key = {"end": "2019", "start": start}
            for col, want in (("usa", usa), ("fra", fra), ("jpn", jpn)):
                self.assertAlmostEqual(golden("peer_labor_share_start_years.csv", key, col + "_change_pp"), want)
        for c, want in (("USA", -4.0), ("CAN", -5.3), ("JPN", -6.1)):
            key = {"source": "OECD 2017", "measure": "total_economy", "country": c}
            self.assertAlmostEqual(golden("peer_labor_share_sources.csv", key, "change_pp"), want)

    def test_shares_sum_to_100(self):
        for name in ("gdi_shares.csv", "ndi_shares.csv", "nonfinancial_corporate_shares.csv"):
            with (R.OUT / name).open(encoding="utf-8", newline="") as h:
                for x in csv.DictReader(h):
                    self.assertLess(abs(float(x["sum"]) - 100), 0.005, f"{name} {x['year']}")


class Checks(unittest.TestCase):
    def test_no_dropped_rows(self):
        R.check_no_missing_rows()

    def test_second_captures(self):
        self.assertGreater(R.check_second_captures(), 500)

    def test_identities(self):
        self.assertLess(R.check_identities(), 0.0045)

    def test_snapshot_kept(self):
        self.assertEqual(R.check_snapshot(), 40)


if __name__ == "__main__":
    unittest.main()
