"""Regression checks for the examples, census and assumptions. SPDX-License-Identifier: MIT"""

import json
from pathlib import Path
import re
import unittest

import verify


class PhaseResetTests(unittest.TestCase):
    def setUp(self):
        self.fibre = verify.Fibre(4)
        self.root = Path(__file__).resolve().parent

    def test_reference_preserves_verdict(self):
        result = verify.check_reference(self.fibre)
        self.assertTrue(result["rechecks_preserve_both_labels"])
        self.assertEqual(result["monoid_size"], 9)
        self.assertIsNone(result["shortest_constant_word_length"])

    def test_counterexample_in_section_one(self):
        v = bytes(map(int, "010010010111111111000000000000000000"))
        f = self.fibre
        a, b = f.anchors[0]
        reset = bytes((a, b)[bit] for bit in v)
        self.assertEqual({reset[f.phase[reset[i]]] for i in f.unit}, {b})
        self.assertTrue(all(reset[reset[i]] == reset[f.mirror[i]] == reset[i] for i in f.unit))
        result = f.audit(v)
        self.assertEqual(result["monoid_size"], 18)
        self.assertEqual(result["shortest_constant_word_length"], 3)

    def test_only_the_second_phase_shift_collapses(self):
        v = bytes(map(int, "001001001111111111000000000000000000"))
        self.assertEqual(self.fibre.audit(v)["shortest_constant_word_length"], 4)

    def test_swap_changes_verdict_without_a_constant_word(self):
        v = bytes(map(int, "010010010101101101000000000000000000"))
        result = self.fibre.audit(v)
        self.assertEqual(result["anchor_rows"], ["01", "10", "01"])
        self.assertFalse(result["rechecks_preserve_both_labels"])
        self.assertIsNone(result["shortest_constant_word_length"])

    def test_reject_bad_labels_length_and_anchors(self):
        for v in (bytes(36), bytes([1])*36, bytes([2])*36, bytes(35)):
            with self.subTest(v=v), self.assertRaises(ValueError):
                self.fibre.audit(v)

    def test_manuscript_counts_match_the_executable_report(self):
        paper = self.root.parents[1] / "papers" / "zba-phase-reset-0.1.md"
        rows = re.findall(r"^\| (\d+) \| ([\d,]+) \| ([\d,]+) \|$",
                          paper.read_text(encoding="utf-8"), re.MULTILINE)
        self.assertEqual(len(rows), 10)
        counts = json.loads((self.root / "results.json").read_text(encoding="utf-8"))
        for i, n, label in ((1, 2, "enumerated_counts_18_states"), (2, 4, "formula_counts_36_states")):
            observed = {row[0]: int(row[i].replace(",", "")) for row in rows}
            self.assertEqual(observed, counts[label])
            self.assertEqual({int(k): v for k, v in observed.items()}, verify.predicted_histogram(n))
            self.assertEqual(sum(observed.values()), 2 ** (9*n - 2))


if __name__ == "__main__":
    unittest.main()
