"""Regression tests for SearchLab's labeled command benchmark."""
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from search_lab import rank
from search_stress import CATALOG, MIN_MARGIN, MIN_SCORE, Result, evaluate, summarize, write_report


class SearchStressTests(unittest.TestCase):
    def test_labels_and_pairs(self):
        rows = list(evaluate())
        self.assertEqual(len(rows), 48)
        self.assertEqual(len({row.query for row in rows}), 48)
        for group in ("Clean", "Deletion", "Transposition"):
            self.assertCountEqual([r.target for r in rows if r.group == group], CATALOG)
        for row in rows:
            if row.group != "Clean":
                self.assertNotIn(row.query, CATALOG)
            if row.group in ("Ambiguous", "Unsupported"):
                self.assertIsNone(row.target)

    def test_unguarded_matches_original_ranker(self):
        for mode in ("words", "trigrams"):
            for row in evaluate(mode):
                ranked = rank(row.query, CATALOG, mode)
                self.assertEqual(row.decide(False), ranked[0] if ranked else None)

    def test_catalog_order_does_not_change_decisions(self):
        self.assertEqual(list(evaluate()), list(evaluate(catalog=reversed(CATALOG))))

    def test_guard_boundaries(self):
        def decide(score, second):
            return Result("Clean", "reset password", "a", "a", "b", score, second).decide()

        self.assertIsNone(decide(0, 0))
        self.assertIsNone(decide(0.9, 0.9))
        self.assertIsNone(decide(MIN_SCORE - 0.001, 0))
        self.assertIsNone(decide(0.8, 0.8 - MIN_MARGIN + 0.001))
        self.assertEqual(decide(MIN_SCORE, 0.1), "a")

    def test_published_results(self):
        rows = list(evaluate())
        self.assertEqual(summarize(rows, False), Counter(correct=36, false_accept=12))
        self.assertEqual(summarize(rows, True),
                         Counter(correct=26, missed=10, false_accept=2, review=10))
        failures = {r.query for r in rows if r.target is None and r.decide()}
        self.assertEqual(failures, {"report", "schedule backup"})

    def test_report_is_standalone_and_wont_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "results.html"
            write_report(evaluate(), output)
            page = output.read_text(encoding="utf-8")
            self.assertNotIn("__SEARCH_ROWS__", page)
            self.assertIn("schedule backup", page)
            with self.assertRaises(FileExistsError):
                write_report(evaluate(), output)


if __name__ == "__main__":
    unittest.main()
