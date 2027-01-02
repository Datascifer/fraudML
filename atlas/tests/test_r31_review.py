import sys
import unittest
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from atlas_assurance.r31_review import partial_reference, salvage_custody, salvage_registry, run
from atlas_assurance.reference import reference, index
from atlas_bench.generator import cases
from atlas_bench.model import context, digest
from atlas_constraints.engine import MAX_TOTAL
from atlas_evidence.fixtures import keys_for_development, fixture_policy
from atlas_evidence.signing import sign
from atlas_proofs.proof import (DOMAIN, VERSION, LIMIT, range_prove, verify_proof,
                                prove, hx)
from atlas_proofs.group import commit, sub, ORDER


class InternalReviewTests(unittest.TestCase):
    def test_reference_sensitivity_and_unchanged_directions(self):
        for p, o in cases(4):
            w, s = reference(p, o), partial_reference(p, o)
            self.assertEqual(w.economic_truth, s.economic_truth)
            self.assertGreaterEqual(s.reserve_lower, w.reserve_lower)
            self.assertGreaterEqual(s.liability_lower, w.liability_lower)
            if w.support != "INSUFFICIENT":
                self.assertEqual(w.support, s.support)
        result = run(2)
        self.assertEqual(result["views"], 24)
        self.assertFalse(result["confirmatory"])
        for m in result["totals"]["whole"]:
            self.assertEqual(result["totals"]["whole"][m].get("economic_false", 0),
                             result["totals"]["partial"][m].get("economic_false", 0))

    def test_duplicate_context_and_unbound_bundle_refused(self):
        p, o = next(cases(1))
        c = deepcopy(p["independent"]["custody"])
        t = o["truth"]
        a = index(t["assets"], "asset_id")
        c["available"] = True
        c["context"] = t["context"]
        c["assets"] = list(a.values()) * 2
        self.assertEqual(salvage_custody(c, a, t["context"]), (0, None, False))
        g = deepcopy(p["independent"]["registry"])
        g["available"] = True
        g["context"] = {"wrong": True}
        self.assertEqual(salvage_registry(g, index(t["obligations"], "obligation_id"),
                         t["contract_caps_cents"], t["context"]), (0, None, False))
        p = deepcopy(p)
        p["case_id"] += "-changed"
        with self.assertRaises(ValueError):
            partial_reference(p, o)

    def test_public_range_is_not_financial_cap(self):
        # Negative control using only synthetic development credentials; no protocol
        # upgrade or changed public semantics. The production prover rejects this.
        self.assertLess(MAX_TOTAL, LIMIT - 1)
        keys = keys_for_development()
        key = keys["verifier"]
        pub = fixture_policy(context("r31-test"), keys)["keys"]["verifier"]
        binding = dict(scope="0"*64, policy="1"*64, input="2"*64,
                       mode="self_report", predicate="reserve_coverage", direction="FAVORABLE")
        left, right = MAX_TOTAL + 1, 0
        with self.assertRaises(ValueError):
            prove(left, right, binding, key)
        a, b = commit(left, 1), commit(right, 2)
        signed = sign(DOMAIN, {"version": VERSION, "binding": binding,
                             "left": hx(a), "right": hx(b)}, key)
        transcript = digest(signed)
        p = {"statement": signed, "ranges": [
            range_prove(left, 1, a, transcript, "left"),
            range_prove(right, 2, b, transcript, "right"),
            range_prove(left-right, (1-2) % ORDER, sub(a,b), transcript, "difference")]}
        self.assertTrue(verify_proof(p, binding, pub))
        self.assertFalse(verify_proof(p, dict(binding, policy="3"*64), pub))
