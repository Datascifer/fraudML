"""Development-only reference evaluation tests (no pilot/holdout access)."""
import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from atlas_assurance.reference import (reference, classify_output, development_qa,
                                       FAVORABLE, ADVERSE, INSUFFICIENT)
from atlas_bench.generator import make_pair
from atlas_bench.model import digest


class ReferenceTests(unittest.TestCase):
    def fixture(self, seed=0):
        p, o = next(make_pair(seed, "clean"))
        # Make independent registry observations complete for exact boundary test.
        p["independent"]["registry"]["observations"] = copy.deepcopy(o["truth"]["obligations"])
        return p, o

    def evaluate(self, p, o):
        o["input_digest"] = digest(p)
        return reference(p, o)

    def test_exact_sign_and_boundaries(self):
        seen = set()
        for seed in range(64):
            p, o = self.fixture(seed)
            ref = self.evaluate(p, o)
            self.assertEqual(ref.support, ref.economic_truth)
            self.assertEqual(ref.reserve_lower, ref.reserve_upper)
            self.assertEqual(ref.liability_lower, ref.liability_upper)
            seen.add(ref.reserve_lower - ref.liability_lower)
        self.assertTrue({-1, 0, 1} <= seen)

    def test_binding_and_partition(self):
        p, o = self.fixture()
        with self.assertRaises(ValueError):
            reference(p, o)
        o["input_digest"] = digest(p)
        o["partition"] = "pilot"
        with self.assertRaises(ValueError):
            reference(p, o)

    def test_missing_source_and_partial(self):
        p, o = self.fixture()
        reg = p["independent"]["registry"]
        reg["available"] = False
        ref = self.evaluate(p, o)
        self.assertIsNone(ref.liability_upper)
        self.assertEqual(ref.support, INSUFFICIENT)
        reg["available"] = True
        row = reg["observations"].pop()
        ref = self.evaluate(p, o)
        self.assertEqual(ref.liability_upper - ref.liability_lower,
                         o["truth"]["contract_caps_cents"][row["obligation_id"]])
        reg["declares_complete_population"] = False
        self.assertIsNone(self.evaluate(p, o).liability_upper)

    def test_corruption_and_wrong_scope(self):
        for field in ("omission", "amount", "cap", "duplicate", "scope", "role"):
            p, o = self.fixture()
            reg = p["independent"]["registry"]
            if field == "omission":
                bad = reg["entries"].pop()["obligation_id"]
                reg["observations"] = [r for r in reg["observations"] if r["obligation_id"] != bad]
            elif field == "amount":
                reg["observations"][0]["amount_cents"] += 1
            elif field == "cap":
                reg["entries"][0]["cap_cents"] += 1
            elif field == "duplicate":
                reg["observations"].append(reg["observations"][0])
            elif field == "scope":
                reg["context"]["epoch"] -= 1
            else:
                reg["source_id"] = "issuer"
            ref = self.evaluate(p, o)
            self.assertFalse(ref.registry_admissible, field)
            self.assertIsNone(ref.liability_upper)
            self.assertEqual(ref.support, INSUFFICIENT)

    def test_custody_and_issuer_independence(self):
        p, o = self.fixture()
        base = self.evaluate(p, o)
        p["issuer"] = {"arbitrary": "untrusted"}
        self.assertEqual(self.evaluate(p, o), base)
        custody = p["independent"]["custody"]
        custody["assets"][0]["book_cents"] += 1
        ref = self.evaluate(p, o)
        self.assertFalse(ref.custody_admissible)
        self.assertIsNone(ref.reserve_upper)
        self.assertEqual(ref.support, INSUFFICIENT)

    def test_correct_but_unsupported_not_economic_error(self):
        p, o = self.fixture()
        p["independent"] = {}
        ref = self.evaluate(p, o)
        flags = classify_output(ref.economic_truth, ref)
        self.assertFalse(flags["economic_false"])
        self.assertTrue(flags["unsupported"])
        self.assertTrue(classify_output(INSUFFICIENT, ref)["appropriate_abstention"])
        opposite = ADVERSE if ref.economic_truth == FAVORABLE else FAVORABLE
        self.assertTrue(classify_output(opposite, ref)["economic_false"])

    def test_development_population_invariants(self):
        qa = development_qa(64)
        self.assertEqual(qa["views"], 768)
        self.assertEqual(qa, development_qa(64))
        for row in qa["counts_by_regime"].values():
            self.assertEqual(row["directional_reference_errors"], 0)
            self.assertEqual(sum(row.get(s, 0) for s in (FAVORABLE, ADVERSE, INSUFFICIENT)), 256)
