import csv
import os
import unittest
from tempfile import TemporaryDirectory

from logparser.Drain import Logcluster, LogParser, Node


class ShortMessageTests(unittest.TestCase):
    def test_single_token_cluster_is_searchable(self):
        parser = LogParser("<Content>")
        root = Node()
        cluster = Logcluster(["ready"], [1])
        parser.addSeqToPrefixTree(root, cluster)

        self.assertIs(parser.treeSearch(root, ["ready"]), cluster)
        self.assertIsNone(parser.treeSearch(root, ["stopped"]))
        self.assertIsNone(parser.treeSearch(root, ["ready", "now"]))
        parser.printTree(root, 0)

    def test_empty_sequences_have_no_parameters(self):
        parser = LogParser("<Content>")
        root = Node()
        cluster = Logcluster([], [1])
        parser.addSeqToPrefixTree(root, cluster)

        self.assertIs(parser.treeSearch(root, []), cluster)
        self.assertIsNone(parser.treeSearch(root, ["ready"]))
        parser.printTree(root, 0)

    def test_short_messages_share_a_template_in_deeper_trees(self):
        with TemporaryDirectory() as directory:
            filename = "worker.log"
            path = os.path.join(directory, filename)
            with open(path, "w") as log:
                log.write("worker 123\nworker 456\nerror 456\nworker 789\n")

            parser = LogParser("<Content>", indir=directory, outdir=directory, depth=5)
            parser.parse(filename)

            self.assertEqual(
                parser.df_log["EventTemplate"].tolist(),
                ["worker <*>", "worker <*>", "error 456", "worker <*>"],
            )
            self.assertEqual(
                parser.df_log["ParameterList"].tolist(), [["123"], ["456"], [], ["789"]]
            )
            with open(path + "_templates.csv", newline="") as templates:
                rows = list(csv.DictReader(templates))
            self.assertEqual(
                {row["EventTemplate"]: int(row["Occurrences"]) for row in rows},
                {"worker <*>": 3, "error 456": 1},
            )
