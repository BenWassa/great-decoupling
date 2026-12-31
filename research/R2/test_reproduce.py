"""Formula tests, identities and golden checks for R2. Run from the repository root:
python3 -m unittest discover -s research/R2 -p 'test_*.py' -v"""
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reproduce as R  # noqa: E402
import report  # noqa: E402


class Formulas(unittest.TestCase):
    def test_payment_known_value(self):
        # 100,000 at 6 percent for 30 years is 599.55 a month (standard amortisation table value)
        self.assertAlmostEqual(R.payment(100000, 6.0), 599.55, places=2)
        self.assertAlmostEqual(R.payment(360, 0, 30), 1.0)

    def test_payment_repays_the_loan(self):
        p, balance = R.payment(200000, 7.2), 200000.0
        for _ in range(360):
            balance = balance * (1 + 0.072 / 12) - p
        self.assertAlmostEqual(balance, 0, places=4)

    def test_growth_and_margin(self):
        self.assertAlmostEqual(R.growth(50, 75), 50)
        self.assertAlmostEqual(R.diff_moe(3, 4), 5)

    def test_bracket_tax(self):
        b = [(0, 10), (100, 20)]
        self.assertAlmostEqual(R.bracket_tax(50, b), 5)
        self.assertAlmostEqual(R.bracket_tax(150, b), 20)
        self.assertEqual(R.bracket_tax(0, b), 0)

    def test_federal_tax_by_hand_2019(self):
        # One earner, 47,684: taxable 23,284 = 1,940 + 12% of 3,884 = 2,406.08. Credit 4,000: 2,406.08 used,
        # refund min(1,593.92; 2,800; 15% of 45,184) = 1,593.92. EITC (52,493 - 47,684) x 21.06% = 1,012.78.
        tax, fica = R.federal_tax(2019, 47684, 0, 0, R.tax_params())
        self.assertAlmostEqual(tax, -1593.92 - 1012.7754, places=2)
        self.assertAlmostEqual(fica, 47684 * 0.0765, places=2)

    def test_federal_tax_by_hand_1985(self):
        # One earner, 17,888: taxable 17,888 - 4 x 1,040 = 13,728; tax 239.80 + 262.80 + 627.20 + 16% of 1,338 = 1,343.88
        tax, _ = R.federal_tax(1985, 17888, 0, 0, R.tax_params())
        self.assertAlmostEqual(tax, 1343.88, places=2)


class Inputs(unittest.TestCase):
    def test_raw_files_match_manifest_and_have_second_check(self):
        errors, n = R.check_raw()
        self.assertEqual(errors, [])
        self.assertGreater(n, 100)

    def test_expenditure_parts_sum_to_totals(self):
        majors, housing = R.ce_identity()
        self.assertLessEqual(majors, 4)
        self.assertLessEqual(housing, 3)

    def test_two_income_publications_agree(self):
        real = R.ann("MEHOINUSA672N")
        p60 = {}
        for r in R.rows("CENSUS_P60286_A2_median_household"):
            p60.setdefault(int(r["year"]), []).append(float(r["median_income_2024usd"]))
        ratios = [min((real[y] / v for v in p60[y]), key=lambda q: abs(q - 1.0246)) for y in range(1984, 2024)]
        self.assertLess(max(ratios) - min(ratios), 0.001)

    def test_published_errors_match_their_own_rse_and_the_saved_means(self):
        n, later = 0, set()
        for r in R.rows("BLS_CE_standard_errors_middle_quintile"):
            m, s, rse = float(r["mean_usd"]), float(r["se_usd"]), float(r["rse_pct"])
            self.assertLess(100 * (s - 0.005) / (m + 0.5) - 0.005, rse + 1e-9, r)
            self.assertGreater(100 * (s + 0.005) / (m - 0.5) + 0.005, rse - 1e-9, r)
            if R.ce(r["item"], "0104")[int(r["year"])] != m:
                later.add((r["year"], r["item"]))
            n += 1
        self.assertEqual(n, 132)
        self.assertEqual(later, {("2020", "TOTALEXP"), ("2020", "HOUSING"), ("2020", "UTILS"), ("2022", "TOTALEXP"), ("2022", "HEALTH")})

    def test_cbo_printed_dollars_and_percents_agree(self):
        for y in R.CBO_ENDS:
            g = R.cbo_growth(y)
            self.assertEqual(round(100 * g["before"] - 100), g["before_printed_pct"])
        for r in R.rows("CBO_income_by_quintile_2023"):
            v = {k: float(x) for k, x in r.items() if k != "group"}
            self.assertAlmostEqual(v["means_tested_transfers_pct"] + v["federal_taxes_pct"], v["net_effect_pct"], delta=0.11)
            self.assertAlmostEqual(v["before_transfers_and_taxes_kusd"] * (1 + v["net_effect_pct"] / 100), v["after_transfers_and_taxes_kusd"], delta=1.4)

    def test_cbo_tax_rates_sit_between_the_before_and_after_growth(self):
        for y, rate in ((2017, 14.9), (2018, 13.7), (2019, 13.9)):
            t = {(r["group"], r["measure"], r["year"]): float(r["value"]) for r in R.rows("CBO_tax_transfer_rates_1979_%d" % y)}
            self.assertEqual(t["middle three quintiles", "average federal tax rate", "1979"], 19.3)
            self.assertEqual(t["middle three quintiles", "average federal tax rate", str(y)], rate)
            for g in ("second quintile", "middle quintile"):
                self.assertLessEqual(t[g, "Medicaid and CHIP transfer rate", str(y)], t[g, "means-tested transfer rate", str(y)])
            g = R.cbo_growth(y)
            self.assertTrue(g["before"] < g["taxes_only_low"] < g["taxes_only"] < g["taxes_only_high"] < g["after_low"])

    def test_2025_cpi_is_flagged_wherever_it_is_used(self):
        for f in report.findings():
            if "MINNFED_CPIU" in f["files"] or "with CPI-U" in f["statement"] or "CPI-U gives" in f["sensitivity"]:
                self.assertRegex(f["sensitivity"], "11.month|11 months", f["id"])

    def test_derived_1979_household_median_rule(self):
        hh = R.ann("MEHOINUSA646N")
        for y in range(1984, 2013):
            self.assertLess(abs(R.household_nominal_from_real(y) / hh[y] - 1), 0.001, y)

    def test_no_interpolation(self):
        h = {r["year"]: r for r in R.table("housing_panel")}
        for y in range(2012, 2022):
            self.assertIsNone(h[y]["existing_price"])
        self.assertIsNone({r["year"]: r for r in R.table("health_panel")}[2007]["family_premium_total"])
        self.assertIsNone(h[1970]["mortgage_rate_pct"])
        for r in R.table("cost_vs_middle_income"):
            if r["start"] != 1979 or r["end"] not in R.CBO_ENDS:
                self.assertIsNone(r["change_vs_cbo_after_transfers_taxes_pct"])

    def test_childcare_instruments_are_not_joined(self):
        seg = R.table("childcare_segments")
        keys = [(r["segment"], r["instrument_and_population"], r["year"]) for r in seg]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual({r["segment"] for r in seg if r["year"] == 2023 and "NHES" in r["instrument_and_population"]}, {"C6"})
        self.assertEqual(max(r["year"] for r in seg if r["segment"] == "C1"), 2011)
        for s in {r["segment"] for r in seg if "SIPP" in r["instrument_and_population"]}:
            years = {r["year"] for r in seg if r["segment"] == s}
            self.assertFalse(min(years) <= 2011 and max(years) > 2011, s)


class Golden(unittest.TestCase):
    """Hand-checked results. A change here means a published number changed."""

    def near(self, a, b, places=1):
        self.assertAlmostEqual(a, b, places=places)

    def test_income(self):
        a, b = R.one("income_panel", year=1984), R.one("income_panel", year=2025)
        self.near(R.growth(a["hh_median_real2025_census"], b["hh_median_real2025_census"]), 41.3)
        self.near(R.growth(a["hh_median_real2025_cpiu"], b["hh_median_real2025_cpiu"]), 25.9)
        self.near(R.growth(a["hh_median_real2025_pce"], b["hh_median_real2025_pce"]), 48.9)

        self.near(R.one("income_start_years", start=1973)["growth_pct"], 34.7)
        self.near(R.one("income_start_years", start=1979)["growth_pct"], 34.7)
        q = [r for r in R.table("uncertainty") if r["item"].startswith("2013 questionnaire change as a share")][0]
        self.near(q["estimate"], 100 * 2150 / 23310)

    def test_middle_income_after_transfers_and_taxes(self):
        # Hand check, same homes: 441.3775 / 94.9325 index points, over 103.509 / 35.143 PCE, over 1.59 = 0.9815
        def m(c, end=2019):
            return R.one("cost_vs_middle_income", category=c, start=1979, end=end)
        home, rent = m("House price, repeat-transaction (FHFA)"), m("Rent (CPI)")
        self.near(home["change_vs_cbo_after_transfers_taxes_pct"], -1.8)
        self.near(home["change_vs_household_pct"], 10.2)
        self.near(rent["change_vs_cbo_after_transfers_taxes_pct"], -4.7)
        # Taxes only, by hand: 85,700 / 60,000 x 0.861 / 0.807 = 1.5239, and 1.560659 / 1.5239 = 1.0241
        self.near(home["change_vs_cbo_after_taxes_only_pct"], 2.4)
        self.near(home["taxes_only_rounding_low_pct"], 2.1)
        self.near(home["taxes_only_rounding_high_pct"], 2.7)
        self.near(rent["change_vs_cbo_after_taxes_only_pct"], -0.6)
        self.near(m("New-home median price")["change_vs_cbo_after_transfers_taxes_pct"], 9.0)
        self.near(m("Public 4-year list tuition (NCES)")["change_vs_cbo_after_transfers_taxes_pct"], 170.5)
        for y in R.CBO_ENDS:
            self.assertEqual({r["category"] for r in R.table("cost_vs_middle_income", start=1979, end=y) if r["sign_differs_household_vs_cbo_after"] == "yes"},
                             {"House price, repeat-transaction (FHFA)", "Rent (CPI)"}, y)
            self.assertLess(m("House price, repeat-transaction (FHFA)", y)["after_rounding_high_pct"], 0)
            # Taxes alone do not flip home prices, in any edition or at any edge of the rounding
            self.assertGreater(m("House price, repeat-transaction (FHFA)", y)["taxes_only_rounding_low_pct"], 0)

    def test_share_margins(self):
        e = R.one("ce_share_errors", year=2022, item="A narrow")
        self.near(e["share_pct"], 39.0)
        self.near(e["margin90_low"], 1.21, 2)
        self.near(R.one("ce_share_errors", year=2012, item="A narrow")["margin90_low"], 0.87, 2)

    def test_housing(self):
        a, b = R.one("housing_panel", year=1984), R.one("housing_panel", year=2025)
        self.near(a["existing_price_to_hh_income"], 72400 / 22420, 2)
        self.near(a["pay_existing_pct_hh_income"], 36.4)
        self.near(b["pay_existing_pct_hh_income"], 29.0)

    def test_shares(self):
        a, b = (R.one("ce_shares", group="middle income quintile", year=y) for y in (1984, 2025))
        self.near(a["def_A_narrow"], 30.7)
        self.near(b["def_A_narrow"], 40.2)

    def test_stress_claims_hold_in_every_year(self):
        for y in R.TEST_YEARS:
            m = {c: R.one("stress_test", year=y, earners=1, case=c, earnings_basis="all")["margin"] for c in ("low", "base", "high")}
            self.assertGreater(m["low"], 0)
            self.assertGreater(m["base"], 0)
            self.assertLess(m["high"], 0)
            self.assertLess(R.one("stress_test_vs_observed", year=y)["observed_budget_margin_one_earner_no_childcare"], 0)
        self.near(R.one("stress_test", year=1985, earners=1, case="base", earnings_basis="all")["margin_pct_after_tax"], 9.0)
        self.near(R.one("stress_test", year=2024, earners=1, case="base", earnings_basis="all")["margin_pct_after_tax"], 10.4)

    def test_food_plan_backcast(self):
        # Moving the February 2000 plan back to December 1990 with the food index lands within 1 percent of the printed 1990 plan.
        fah = {r["month"]: float(r["value"]) for r in R.rows("CUUR0000SAF11_selected_months")}
        f = R.model_inputs()["food"]["low"]
        self.assertLess(abs(f[2000][0] * fah["1990-12"] / fah["2000-02"] / f[1990][0] - 1), 0.01)

    def test_goods_fell_relative_to_every_income_measure(self):
        for c in ("Food at home (CPI)", "Apparel (CPI)", "New vehicles (CPI)", "All durables (CPI)"):
            for r in R.table("cost_vs_income", category=c):
                for k in ("household_income", "family_income", "median_full_time_earnings"):
                    self.assertLess(r["change_vs_%s_pct" % k], 0, (c, r["start"], r["end"], k))


class Text(unittest.TestCase):
    def test_register_is_complete(self):
        fs = report.findings()
        self.assertEqual([f["id"] for f in fs], ["R2-E%03d" % (i + 1) for i in range(len(fs))])
        for f in fs:
            for k in report.FIELDS:
                self.assertTrue(f[k], (f["id"], k))

    def test_bold_numbers_in_evidence_pack_exist_in_the_register(self):
        with open(os.path.join(R.HERE, "evidence-pack.md")) as fh:
            pack = fh.read()
        with open(os.path.join(R.HERE, "findings.md")) as fh:
            reg = fh.read()
        bold = [b for b in re.findall(r"\*\*([^*]+)\*\*", pack) if re.search(r"\d", b)]
        self.assertGreater(len(bold), 20)
        for b in bold:
            for num in re.findall(r"-?\d[\d,]*\.?\d*", b):
                self.assertIn(num, reg, b)
        for ref in set(re.findall(r"R2-E\d{3}", pack)):
            self.assertIn("### " + ref, reg)

    def test_no_em_dashes(self):
        for f in os.listdir(R.HERE):
            if f.endswith((".md", ".py")):
                with open(os.path.join(R.HERE, f)) as fh:
                    self.assertNotIn(chr(0x2014), fh.read(), f)

    def test_check_mode_passes(self):
        self.assertEqual(R.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()
