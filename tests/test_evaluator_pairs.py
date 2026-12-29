import unittest

import pandas as pd

from logparser.utils.evaluator import get_accuracy


class EvaluatorPairsTest(unittest.TestCase):
    def test_no_common_pairs(self):
        truth = pd.Series(["a", "a", "b", "b"])
        parsed = pd.Series(["x", "y", "x", "y"])
        self.assertEqual(get_accuracy(truth, parsed), (0., 0., 0., 0.))

    def test_singletons_preserve_exact_event_accuracy(self):
        truth = pd.Series(["a", "b"])
        parsed = pd.Series(["x", "y"])
        self.assertEqual(get_accuracy(truth, parsed), (0., 0., 0., 1.))

    def test_partial_match_with_repeated_batch_indices(self):
        index = [0, 1, 0, 1, 0]
        truth = pd.Series(["a", "a", "a", "b", "b"], index=index)
        parsed = pd.Series(["x", "x", "y", "z", "z"], index=index)
        self.assertEqual(get_accuracy(truth, parsed), (1., 0.5, 2 / 3, 0.4))

    def test_index_alignment_with_reordered_labels(self):
        truth = pd.Series(["a", "b", "a"], index=[11, 13, 15])
        parsed = pd.Series(["x", "x", "y"], index=[15, 11, 13])
        self.assertEqual(get_accuracy(truth, parsed), (1., 1., 1., 1.))
