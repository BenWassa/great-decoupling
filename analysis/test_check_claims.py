"""The check must pass on the real files and fail on damaged ones.

  python3 -m unittest discover -s analysis -p 'test_*.py' -v
"""
import csv
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_proof_panels
import check_claims as cc

FILES = ("claim-ledger.csv", "claim-values.csv", "brief.md", "proof-panels.md")


class Damage(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name) / "analysis"
        self.dir.mkdir()
        for name in FILES:
            shutil.copy(cc.ANALYSIS / name, self.dir / name)

    def tearDown(self):
        self.tmp.cleanup()

    def errors(self):
        return cc.check(cc.REPO, self.dir)[0]

    def change(self, name, old, new, count=1):
        path = self.dir / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, count), encoding="utf-8")

    def edit_row(self, name, find, **new):
        path = self.dir / name
        rows, names = cc.read_csv(path), cc.fields(path)
        hits = [r for r in rows if all(r[k] == v for k, v in find.items())]
        self.assertTrue(hits)
        hits[0].update(new)
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, names, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)

    def assertFails(self, part):
        found = self.errors()
        self.assertTrue(any(part in e for e in found), f"'{part}' not in {found[:5]}")

    def test_real_files_pass(self):
        self.assertEqual(self.errors(), [])

    def test_wrong_number_in_claim_and_map(self):
        # both the sentence and its map say 168: only the saved table knows better
        self.change("claim-ledger.csv", "rose 158%, while average", "rose 168%, while average")
        self.edit_row("claim-values.csv", {"claim_id": "A01", "n": "1"}, printed="168")
        self.assertFails("A01 #1 '168': the table gives 157.8484")

    def test_number_changed_in_claim_only(self):
        self.change("claim-ledger.csv", "64% in BLS consumer prices.", "46% in BLS consumer prices.")
        self.assertFails("A01: '46' in the claim text has no mapping")

    def test_unmapped_number_added(self):
        self.change("claim-ledger.csv", "not the typical worker,", "not the typical worker, who got 12%,")
        self.assertFails("A01: '12' in the claim text has no mapping")

    def test_swapped_numbers(self):
        self.change("claim-ledger.csv", "36% of median pretax household income in 1984, 24% in 2000",
                    "24% of median pretax household income in 1984, 36% in 2000")
        self.assertFails("different order")

    def test_rounding_must_match_decimals(self):
        self.edit_row("claim-values.csv", {"claim_id": "A01", "n": "1"}, decimals="1")
        self.assertFails("A01 #1")

    def test_wrong_and_unmapped_number_in_brief(self):
        self.change("brief.md", "rose 140%", "rose 150%")
        self.assertFails("'150' does not belong to a claim")

    def test_brief_number_without_link(self):
        self.change("brief.md", "## Evidence gaps", "Pay rose 39% in that time.\n\n## Evidence gaps")
        self.assertFails("'39' does not belong to a claim")

    def test_unlinked_claim_code_in_brief(self):
        self.change("brief.md", "## Evidence gaps", "See A03 for this.\n\n## Evidence gaps")
        self.assertFails("A03 is not linked")

    def test_barred_and_unknown_evidence(self):
        self.edit_row("claim-ledger.csv", {"claim_id": "A03"}, evidence_ids="R1-E010")
        self.assertFails("R1-E010 is barred")
        self.edit_row("claim-ledger.csv", {"claim_id": "A03"}, evidence_ids="R1-E099")
        self.assertFails("R1-E099 is not in review 3")

    def test_duplicate_id(self):
        self.edit_row("claim-ledger.csv", {"claim_id": "B02"}, claim_id="B01")
        self.assertFails("B01: used twice")

    def test_causal_type_and_wording(self):
        self.edit_row("claim-ledger.csv", {"claim_id": "C08"}, type="causal")
        self.assertFails("type 'causal'")
        self.change("claim-ledger.csv", "This is an accounting match, not an explanation",
                    "This happened because of profit")
        self.assertFails("cause word")

    def test_size_in_words_is_not_a_way_round(self):
        self.change("claim-ledger.csv", "The 2025 values are projections,",
                    "The ratio doubled. The 2025 values are projections,")
        self.assertFails("size word 'doubled'")

    def test_number_from_outside_processed_tables(self):
        self.edit_row("claim-values.csv", {"claim_id": "B12", "n": "1"},
                      file="research/R2/data/raw/SHED_by_year.csv")
        self.assertFails("is not a processed table")

    def test_stale_panels(self):
        self.change("proof-panels.md", "Do not edit by hand.", "Edited by hand.")
        self.assertFails("proof-panels.md is out of date")


class Parts(unittest.TestCase):
    def test_tokens(self):
        self.assertEqual(cc.tokens("R1-E001 and A03: +4.5, -3% (-0.06), 1946-1981, $2,920."),
                         ["4.5", "-3", "-0.06", "1946", "1981", "2,920"])
        self.assertEqual(cc.tokens("the top 1% held 23%", ["top 1%"]), ["23"])

    def test_rounding(self):
        self.assertTrue(cc.rounds_to(157.8484, "158", 0))
        self.assertFalse(cc.rounds_to(157.4, "158", 0))
        self.assertTrue(cc.rounds_to(-0.0279, "-0.03", 2))
        self.assertFalse(cc.rounds_to(0.0279, "-0.03", 2))

    def test_transformations_are_arithmetic_only(self):
        self.assertAlmostEqual(cc.arithmetic("(b/a-1)*100", {"a": 50.0, "b": 75.0}), 50.0)
        with self.assertRaises(ValueError):
            cc.arithmetic("__import__('os')", {"a": 1.0})

    def test_review_lists(self):
        allowed, barred = cc.parse_review((cc.REPO / cc.REVIEW).read_text(encoding="utf-8"))
        self.assertIn("R2-E034", allowed)
        self.assertEqual(barred, {"R1-E010", "R1-E011", "R1-E022", "R2-E023", "R2-E028", "R2-E031",
                                  "R2-E032", "R2-E033", "R3-E005", "R3-E015", "R3-E023"})
        self.assertFalse(allowed & barred)

    def test_a11_holds_at_every_split_year_it_names(self):
        path = cc.REPO / "research/R1/data/processed/break_profiles.csv"
        for deflator in ("PCE", "BLS consumer"):
            rows = {int(r["candidate_year"]): r for r in cc.read_csv(path)
                    if r["series"] == f"gap: NFB productivity - mean comp, {deflator}"}
            for year in range(1957, 2001):
                self.assertGreater(float(rows[year]["mean_growth_after_year"]),
                                   float(rows[year]["mean_growth_to_year"]), (deflator, year))

    def test_panel_for_each_cited_claim(self):
        text = build_proof_panels.build()
        brief = (cc.ANALYSIS / "brief.md").read_text(encoding="utf-8")
        for claim, anchor in set(cc.LINK.findall(brief)):
            self.assertEqual(text.count(f'<a id="{anchor}"></a>'), 1, claim)


if __name__ == "__main__":
    unittest.main()
