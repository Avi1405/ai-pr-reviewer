import json
import unittest

from corpus import IDS, ROOT, digest, fixture
from replay import CHECK, MUTANT_CHECK, classify
from review import ARMS, parse, prompt
from score import evaluate, verify_freeze


class EvaluationTests(unittest.TestCase):
    def test_corpus_and_pairing(self):
        verify_freeze()
        gold = json.loads((ROOT / "gold.json").read_text())
        self.assertEqual(list(gold), list(IDS))
        for case in IDS:
            context, base, head, check, _ = fixture(case)
            self.assertNotEqual(base, head)
            generic = prompt(case, "generic")
            self.assertIn(context, generic)
            self.assertNotIn(check, generic)
            self.assertEqual(generic.replace(ARMS["generic"], ARMS["risk"]), prompt(case, "risk"))

    def test_replay_record(self):
        record = json.loads((ROOT / "results" / "replay.json").read_text())
        self.assertEqual(set(record["cases"]), set(IDS))
        for case, row in record["cases"].items():
            _, base, head, probe, want = fixture(case)
            self.assertEqual(row["expected"], want)
            self.assertEqual(row["check_sha256"], digest((CHECK % probe).encode()))
            for key, source in (("base", base), ("head", head)):
                self.assertEqual(row[key + "_sha256"], digest(source.encode()))
            self.assertEqual(row["outcome"], classify(row["base"], row["head"], want))
            if case in ("05", "09"):
                self.assertEqual(row["mutation_check_sha256"], digest(MUTANT_CHECK.encode()))
                self.assertEqual((row["base_mutation"], row["head_mutation"]),
                                 ("caught", "survived"))

    def test_outcomes(self):
        for a, b, expected in [
            ("x", "y", "observed regression"), ("x", "x", "not reproduced"),
            ("y", "x", "observed improvement"), ("y", "y", "pre-existing or incompatible"),
            (None, "x", "inconclusive"), ("x", None, "inconclusive")]:
            self.assertEqual(classify(a, b, "x"), expected)

    def test_abstention(self):
        for raw in ("incomplete", "[{}]", "null", '[{"severity":"HIGH"}]'):
            self.assertIsNone(parse(raw))
        self.assertEqual(parse("[]"), [])
        self.assertEqual(evaluate({}, [], [])["abstain"], 0)
        row = evaluate({"a": ["critical"]}, None, [])
        self.assertEqual((row["misses"], row["abstain"]), (["a"], 1))

    def test_detection_is_independent_of_severity(self):
        gold = {"a": ["critical"], "b": ["medium"]}
        marks = [[["a", 1, 1, "first"]], [["b", 2, 1, "second"]]]
        findings = [{"severity": "high"}, {"severity": "high"}]
        row = evaluate(gold, findings, marks)
        self.assertEqual((row["critical"], row["exact"], row["first"], row["ordered"]),
                         (1, 0, 1, 0))
        findings[0]["severity"] = "critical"
        self.assertEqual(evaluate(gold, findings, marks)["ordered"], 1)
        self.assertEqual(evaluate(gold, findings[::-1], marks[::-1])["first"], 0)
        with self.assertRaises(ValueError):
            evaluate(gold, findings, [marks[0], marks[0]])

    def test_split_and_control(self):
        item = [{"severity": "high"}]
        row = evaluate({"a": ["high"]}, item, [[["a", 2, 1, "valid"], ["fp", 0, 0, "invented"]]])
        self.assertEqual((row["exact"], row["fp"], row["clean_fp"]), (1, 1, 0))
        self.assertEqual(evaluate({}, item, [[["fp", 0, 0, "invented"]]])["clean_fp"], 1)


if __name__ == "__main__":
    unittest.main()
