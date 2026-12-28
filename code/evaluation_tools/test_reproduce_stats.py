"""Regression tests for table shape, paired comparisons and example entry points."""
import contextlib
import io
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

from code.evaluation_tools import reproduce_stats as stats


class TestPublishedData(unittest.TestCase):
    def test_all_files_parse_and_totals_reconcile(self):
        for path in stats.DATA_DIR.glob("*.csv"):
            with self.subTest(path=path.name):
                stats.load_csv(path.name)
        with contextlib.redirect_stdout(io.StringIO()):
            stats.main()

    def test_extra_field_and_duplicate_header_are_rejected(self):
        for value in ("id,note\n1,only,one\n", "id,id\n1,2\n", "id,score\n1\n"):
            with patch.object(Path, "open", return_value=io.StringIO(value)):
                with self.assertRaises(ValueError):
                    stats.load_csv("example.csv")

    def test_direct_note_keeps_embedded_comma(self):
        rows = stats.load_csv("field24_models_deepseek.csv")
        note = next(r["notes"] for r in rows if r["arm"] == "DSDirect")
        self.assertIn(", visible only", note)
        self.assertIn("two text errors", note)

    def test_same_margins_different_pairs(self):
        def result(answers):
            return stats.paired([{"a": a, "b": b} for a, b in zip("0011", answers)], "a", "b")

        self.assertEqual(result("0011"), (0, 0, 2, 2))
        self.assertEqual(result("1100"), (2, 2, 0, 0))

    def test_exact_binomial(self):
        self.assertAlmostEqual(stats.exact_binomial_two_sided(4, 0), 0.125)
        self.assertEqual(stats.exact_binomial_two_sided(0, 0), 1)
        self.assertEqual(stats.exact_binomial_two_sided(2, 2), 1)

    def test_zero_error_bound_threshold(self):
        n = stats.min_trials_for_upper_bound()
        self.assertGreater(stats.bernoulli_zero_error_upper_95(n - 1), .02)
        self.assertLessEqual(stats.bernoulli_zero_error_upper_95(n), .02)

    def test_offline_entry_points(self):
        for args in (["code/mcp_hybrid_rag_bridge/server_reference.py"],
                     ["-m", "code.mcp_hybrid_rag_bridge.server_reference"]):
            result = subprocess.run(
                [sys.executable, "-B", "-S", *args, "--check"],
                cwd=stats.DATA_DIR.parent, text=True, capture_output=True, timeout=15,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Offline adapter imports OK", result.stdout)
