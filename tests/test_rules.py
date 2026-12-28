import csv
import unittest
from src.run import ROOT, load, analyse, validate


class Rules(unittest.TestCase):
    def setUp(self):
        self.rows, self.c = load()
        self.out = analyse(self.rows, self.c)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            validate(self.rows + self.rows[:1], self.c)

    def test_reference_output(self):
        with (ROOT / "examples/results.csv").open(encoding="utf8", newline="") as f:
            self.assertEqual(
                list(csv.DictReader(f)),
                [{k: str(v) for k, v in x.items()} for x in self.out],
            )

    def test_hard_filters(self):
        a = {r["candidate"]: r["decision"] for r in self.out if r["source"] == "A"}
        self.assertEqual(
            (a["B"], a["C"], a["F"]),
            ("existing relation", "club restriction", "incompatible group"),
        )

    def test_specialist(self):
        self.assertEqual(self.out[0]["candidate"], "D")

    def test_fallback(self):
        self.assertEqual(
            next(r for r in self.out if r["source"] == "G")["specialist"], 0
        )

    def test_empty_shortlist(self):
        self.assertFalse(
            any(r["decision"] == "recommend" for r in self.out if r["source"] == "F")
        )
