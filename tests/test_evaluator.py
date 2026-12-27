import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from logparser.utils.evaluator import evaluate


class TestEvaluator(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.truth = Path(directory.name) / "truth.csv"
        self.result = Path(directory.name) / "result.csv"
        self.truth.write_text("LineId,EventId\n1,A\n2,A\n3,A\n4,B\n5,B\n")

    def test_row_order_does_not_change_metrics(self):
        self.result.write_text("LineId,EventId\n3,X\n1,X\n4,Y\n5,Y\n2,X\n")
        self.assertEqual(evaluate(self.truth, self.result), (1.0, 1.0))

    def test_unlabelled_lines_do_not_require_predictions(self):
        self.truth.write_text("LineId,EventId\n11,A\n22,\n33,A\n44,B\n55,B\n")
        self.result.write_text("LineId,EventId\n11,X\n33,X\n44,Y\n55,Y\n")
        self.assertEqual(evaluate(self.truth, self.result), (1.0, 1.0))

    def test_duplicate_line_id_is_ambiguous(self):
        self.result.write_text("LineId,EventId\n1,X\n2,X\n2,X\n4,Y\n5,Y\n")
        with self.assertRaises(ValueError):
            evaluate(self.truth, self.result)

    def test_missing_labelled_line_cannot_be_replaced_by_another(self):
        self.result.write_text("LineId,EventId\n1,X\n2,X\n3,X\n4,Y\n6,Y\n")
        with self.assertRaisesRegex(ValueError, "LineId"):
            evaluate(self.truth, self.result)

    def test_positional_fallback_without_line_ids(self):
        self.result.write_text("EventId\nX\nX\nX\nY\nY\n")
        self.assertEqual(evaluate(self.truth, self.result), (1.0, 1.0))
