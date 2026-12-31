"""Formula tests and golden checks for the R1 evidence pack. Standard library only."""
import math
import random
import unittest

import r1_analysis as r1


def close(a, b, tol):
    return abs(a - b) <= tol


class Formulas(unittest.TestCase):
    def test_growth_and_log_rate(self):
        x = {2000: 100.0, 2010: 200.0}
        self.assertAlmostEqual(r1.growth(x, 2000, 2010), 100.0)
        self.assertAlmostEqual(r1.log_rate(x, 2000, 2010), 10 * math.log(2))

    def test_growth_does_not_depend_on_base_year(self):
        d = r1.load()
        x = d["prod"]["nfb_gross"]
        y = {k: 7.3 * v for k, v in x.items()}
        self.assertAlmostEqual(r1.log_rate(x, 1960, 2019), r1.log_rate(y, 1960, 2019))

    def test_missing_is_never_filled(self):
        self.assertIsNone(r1.num("."))
        q = {"2025-%02d-01" % m: 1.0 for m in range(1, 13)}
        q["2025-10-01"] = None
        self.assertEqual(r1.annual_mean(q, 12), {})
        self.assertNotIn(2025, r1.load()["defl"]["cpi_u"])
        self.assertRaises(ValueError, r1.num, "inf")

    def test_ols_newey_west_known_line(self):
        x = [float(i) for i in range(30)]
        rng = random.Random(1)
        y = [2 + 0.5 * v + rng.gauss(0, 0.01) for v in x]
        a, b, se, r2 = r1.ols_nw(x, y, 2)
        self.assertTrue(close(a, 2, 0.02) and close(b, 0.5, 0.002) and r2 > 0.999 and se < 0.001)

    def test_decomposition_is_an_exact_identity(self):
        d = r1.load()
        for k in ("bls_consumer", "pce", "c_cpi_u_ext"):
            for s in (1979, 1995, 2007):
                r = r1.decompose(d, s, 2025, k)
                parts = (r["depreciation"] + r["labour_share_net_of_depreciation"] + r["price_wedge"]
                         + r["benefits"] + r["mean_to_median_and_mismatch"])
                self.assertAlmostEqual(parts, r["total_gap"], places=9)

    def test_mean_decomposition_adds_up(self):
        for r in r1.mean_decomposition_rows(r1.load()):
            self.assertAlmostEqual(r["labour_share"] + r["price_wedge"], r["total_gap"], places=9)


class BreakTests(unittest.TestCase):
    def series(self, shift, cut=30, n=70, seed=5):
        rng = random.Random(seed)
        return [rng.gauss(0, 1) + (shift if i >= cut else 0) for i in range(n)]

    def test_profile_matches_brute_force(self):
        x = self.series(1.0)
        n = len(x)
        for i, f, ss1 in r1.mean_shift_profile(x, 7):
            sse = lambda v: sum((a - sum(v) / len(v)) ** 2 for a in v)
            s0, s1 = sse(x), sse(x[:i]) + sse(x[i:])
            self.assertAlmostEqual(ss1, s1, places=8)
            self.assertAlmostEqual(f, (s0 - s1) / (s1 / (n - 2)), places=7)

    def test_finds_a_planted_break_and_not_1973(self):
        years = list(range(1950, 2020))
        x = self.series(4.0, cut=45)          # last year of the old regime: 1994
        r, _ = r1.test_growth_break(years, x, 0.10, random.Random(1), reps=199)
        self.assertEqual(r["best_year"], 1994)
        self.assertLess(r["p_ar1_bootstrap"], 0.02)
        self.assertEqual(r["bic_best_n_breaks"], 1)
        self.assertEqual(r["in_lr_set_1973"], "no")

    def test_no_break_is_usually_not_flagged(self):
        years = list(range(1950, 2020))
        flagged = 0
        for s in range(40):
            r, _ = r1.test_growth_break(years, self.series(0.0, seed=100 + s), 0.10,
                                        random.Random(s), reps=99)
            flagged += r["p_ar1_bootstrap"] <= 0.05
        self.assertLessEqual(flagged, 6)

    def test_searching_costs_significance(self):
        years = list(range(1950, 2020))
        x = self.series(0.9, cut=24)
        r, _ = r1.test_growth_break(years, x, 0.10, random.Random(2), reps=499)
        self.assertGreaterEqual(r["p_ar1_bootstrap"], r["p_1973_if_prechosen"] - 0.05)

    def test_two_planted_breaks(self):
        x = self.series(0.0)
        x = [v + (5 if 25 <= i < 48 else 0) for i, v in enumerate(x)]
        self.assertEqual(r1.best_mean_breaks(x, 7, 2)[1], (25, 48))

    def test_hinge_finds_kink(self):
        rng = random.Random(3)
        y = [0.5 * i + 1.5 * max(0, i - 40) + rng.gauss(0, 0.5) for i in range(70)]
        r = r1.test_hinge(list(range(1950, 2020)), y, 0.10, random.Random(4), reps=99)
        self.assertLessEqual(abs(r["best_year"] - 1990), 1)

    def test_multiple_testing_adjustment(self):
        gr = [{"series": "gap: %d" % i, "trim": "10%", "sample": "x", "best_year": 1, "p_ar1_bootstrap": p}
              for i, p in enumerate((0.01, 0.04, 0.03, 0.5))]
        hi = [{"series": r["series"], "sample": "x", "best_year": 1, "p_ar1_bootstrap": 0.02,
               "p_random_walk_null": 0.5} for r in gr]
        out = r1.multiple_testing(gr, hi)
        self.assertEqual(len(out), 12)
        self.assertAlmostEqual(out[4]["p_holm"], 0.08)
        for got, want in zip(out, ((0.01, 0.04, 0.04), (0.03, 0.09, 0.16 / 3), (0.04, 0.09, 0.16 / 3),
                                   (0.5, 0.5, 0.5))):
            self.assertAlmostEqual(got["p_value"], want[0])
            self.assertAlmostEqual(got["p_holm"], want[1])
            self.assertAlmostEqual(got["q_benjamini_hochberg"], want[2])

    def test_bootstrap_is_reproducible(self):
        a = r1.ar1_draw(0.5, [-1.0, 1.0], 20, random.Random("x"))
        self.assertEqual(a, r1.ar1_draw(0.5, [-1.0, 1.0], 20, random.Random("x")))


class Golden(unittest.TestCase):
    """Published values that were not used to build the tables."""
    @classmethod
    def setUpClass(cls):
        cls.d = r1.load()

    def test_raw_files_match_manifest(self):
        self.assertEqual(r1.manifest_problems(), [])

    def test_source_checks_within_tolerance(self):
        for r in r1.source_checks(self.d):
            self.assertLessEqual(r["max_abs_difference"], r["tolerance"], r["check"])

    def test_bls_2024_annual_levels(self):
        for s, v in (("OPHNFB", 115.8), ("COMPNFB", 138.6), ("IPDNBS", 124.1)):
            self.assertTrue(close(self.d["q"][s][2024], v, 0.06), s)

    def test_bls_2011_periods(self):
        p = self.d["prod"]["nfb_gross"]
        self.assertTrue(close(100 * ((p[1973] / p[1947]) ** (1 / 26) - 1), 2.8, 0.05))

    def test_epi_median_endpoint(self):
        m = r1.real(self.d, "median_hourly_wage_epi", "c_cpi_u_ext")
        self.assertAlmostEqual(r1.growth(m, 1979, 2025), 30.0, places=6)

    def test_census_medians_as_printed(self):
        t = lambda f: {r["year"]: r for r in r1.read_csv(r1.RAW / f)}
        a, b, c = (t(f) for f in ("census_p60-249_tableA4_ftyr.csv", "census_slides_2022_ftyr_2021usd.csv",
                                  "census_slides_2023_ftyr_2022usd.csv"))
        for y, m, w in (("1960", 36950, 22419), ("1973", 52421, 29688), ("2000", 50391, 37148),
                        ("2013", 50033, 39157)):
            self.assertEqual((float(a[y]["men_median_2013usd"]), float(a[y]["women_median_2013usd"])), (m, w))
        for y, m, w in (("1960", 43095, 26148), ("1973", 61140, 34626), ("2021", 61180, 51226)):
            self.assertEqual((float(b[y]["men_median_2021usd"]), float(b[y]["women_median_2021usd"])), (m, w))
        for y, m, w in (("1960", 43770, 26560), ("1973", 62150, 35200), ("2022", 62350, 52360)):
            self.assertEqual((float(c[y]["men_median_2022usd"]), float(c[y]["women_median_2022usd"])), (m, w))
        n = self.d["nominal"]
        self.assertEqual([n["census_ft_men_joined"][y] for y in (2023, 2024, 2025)], [66790, 71090, 72380])
        self.assertEqual([n["census_ft_women_joined"][y] for y in (2023, 2024, 2025)], [55240, 57520, 60760])
        self.assertNotIn(2023, n["census_ft_men"])

    def test_growth_from_printed_census_dollars(self):
        g = lambda k: r1.growth(self.d["real_only"][k], 1973, 2013)
        self.assertAlmostEqual(g("census_ft_men_2013usd"), 100 * (50033 / 52421 - 1), places=9)
        self.assertAlmostEqual(g("census_ft_women_2013usd"), 100 * (39157 / 29688 - 1), places=9)

    def test_1973_is_first_for_men_and_not_for_women_or_mean_pay(self):
        for r in r1.read_csv(r1.PROC / "break_tests_growth.csv"):
            if r["series"].startswith("gap") and r["rank_1973"]:
                men = "median FT men" in r["series"]
                self.assertEqual(r["best_year"] == "1973", men, r["series"])
                self.assertGreater(float(r["p_ar1_bootstrap"]), 0.05, r["series"])

    def test_both_break_tests_give_the_counts_the_readme_states(self):
        """22 gap series span 1973. Growth test: 0 pass. Slope test: 11, and 2 under both nulls."""
        spans = lambda r: (r["series"].startswith("gap") and "median hourly" not in r["series"]
                           and "weekly" not in r["series"])
        growth, slope = {}, {}
        for f, out in (("break_tests_growth.csv", growth), ("break_tests_level_hinge.csv", slope)):
            for r in r1.read_csv(r1.PROC / f):
                if spans(r) and r.get("trim", "10%") == "10%":
                    out.setdefault(r["series"], r)      # longest sample comes first
        self.assertEqual((len(growth), len(slope)), (22, 22))
        ok = lambda r, c: float(r[c]) <= 0.05
        self.assertEqual(sum(ok(r, "p_ar1_bootstrap") for r in growth.values()), 0)
        first = {s: r for s, r in slope.items() if ok(r, "p_ar1_bootstrap")}
        self.assertEqual(len(first), 11)
        self.assertEqual((min(int(r["best_year"]) for r in first.values()),
                          max(int(r["best_year"]) for r in first.values())), (1968, 2000))
        both = {s: r["best_year"] for s, r in first.items() if ok(r, "p_random_walk_null")}
        self.assertEqual(both, {"gap: NFB productivity - median FT men, CPI-U-RS (P60-249)": "1978",
                                "gap: NFB productivity - median FT women, CPI-U-RS (P60-249)": "1997"})

    def test_no_gap_series_survives_the_multiple_testing_correction(self):
        rows = [r for r in r1.read_csv(r1.PROC / "multiple_testing.csv") if r["family"] == "gap"]
        self.assertEqual(len(rows), 75)                 # 25 series, three p-values each
        self.assertGreater(min(float(r["p_holm"]) for r in rows), 0.05)
        self.assertGreater(min(float(r["q_benjamini_hochberg"]) for r in rows), 0.05)

    def test_epi_lines_rebuild_from_the_named_deflator(self):
        at = {(r["line"], r["version"].split(" / ")[-1], r["start"], r["end"]): r["growth_pct"]
              for r in r1.epi_deflator_rows(self.d)}
        for line, s, e in (("net productivity", 1973, 2019), ("typical compensation", 1979, 2018)):
            self.assertTrue(close(at[(line, "EPI table", s, e)], at[(line, "spliced CPI", s, e)], 1.0), line)

    def test_quoted_numbers_match_processed_tables(self):
        tables = {}
        n = 0
        for r in r1.read_csv(r1.HERE / "evidence-values.csv"):
            t = tables.setdefault(r["processed_file"], r1.read_csv(r1.PROC / r["processed_file"]))
            row = t[int(r["row"]) - 2]
            for kv in r["filter"].split(" & "):
                k, v = kv.split("=", 1)
                self.assertEqual(row[k], v)
            dec = len(r["value"].split(".")[1]) if "." in r["value"] else None
            got = row[r["column"]]
            if dec is None and "." in got:
                dec = 0
            self.assertEqual(got if dec is None else "%.*f" % (dec, float(got)), r["value"])
            n += 1
        self.assertGreater(n, 300)

    def test_superseded_exhibit_arithmetic(self):
        rows = r1.read_csv(r1.OLD / "observations-q1.csv")
        g = r1.old_growth(rows)["1973"]
        for a, b in zip(g, (151.0957, 62.26653, 120.82547)):
            self.assertAlmostEqual(a, b, places=4)

    def test_only_2025_anchors_were_revised(self):
        bad = {r["period"] for r in r1.reconcile_old() if r["status"] != "reconciles"}
        self.assertEqual(bad, {"2025-01-01"})


if __name__ == "__main__":
    unittest.main()
