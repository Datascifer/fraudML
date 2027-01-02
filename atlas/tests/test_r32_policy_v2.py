import json
import sys
import unittest
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from atlas_constraints.engine import MAX_TOTAL
from atlas_proofs.group import ORDER
from atlas_proofs import policy_v2, proof
from atlas_proofs.r32_development import run


class CappedProofTests(unittest.TestCase):
    def test_deterministic_validation_report(self):
        actual = run()
        expected = json.loads((ROOT/"research"/"R32_PROOF_VALIDATION.json").read_text())
        self.assertEqual(actual, expected)
        self.assertEqual(actual["checks_passed"], 57)
        self.assertFalse(actual["confirmatory"])
        self.assertTrue(actual["hidden_shared_fault"]["authorized_accepted"])

    def test_arithmetic_no_wrap_fixed_boundary_grid(self):
        # Independent scalar arithmetic check, not a cryptographic security proof.
        cap, limit, q = policy_v2.CAP, proof.LIMIT, ORDER
        self.assertEqual(cap, MAX_TOTAL)
        self.assertGreater(q, 2*limit)
        values = (0, 1, cap-1, cap, cap+1, limit-1)
        for a, b in product(values, repeat=2):
            for favorable in (True, False):
                diff = a-b if favorable else b-a-1
                residues = ((cap-a) % q, (cap-b) % q, diff % q)
                range_relation = all(0 <= r < limit for r in residues)
                integer_relation = a <= cap and b <= cap and (
                    a >= b if favorable else a < b)
                self.assertEqual(range_relation, integer_relation, (a, b, favorable))

    def test_manifest_and_tamper(self):
        import hashlib
        import tempfile
        from atlas_proofs.r32_review_manifest import verify
        # This manifest belongs to the frozen R32a/c commit. A later checkout
        # intentionally differs; verify the historical snapshot explicitly,
        # and exercise the verifier against a local fixture in this test.
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d/"research").mkdir()
            (d/"example").write_bytes(b"test")
            m = {"profile": "r32-review-manifest-v1",
                 "files": {"example": hashlib.sha256(b"test").hexdigest()}}
            (d/"research"/"R32_REVIEW_MANIFEST.json").write_text(json.dumps(m))
            self.assertEqual(verify(d)["matched"], 1)
            (d/"example").write_bytes(b"changed")
            with self.assertRaises(ValueError):
                verify(d)
            m["files"] = {"../outside": "0"*64}
            (d/"research"/"R32_REVIEW_MANIFEST.json").write_text(json.dumps(m))
            with self.assertRaises(ValueError):
                verify(d)

    def test_reconciled_authorized_direction_and_input_tamper(self):
        from copy import deepcopy
        from atlas_bench.generator import make_pair
        from atlas_constraints.engine import ADVERSE
        from atlas_evidence.fixtures import sign_public, keys_for_development
        from atlas_proofs import audit_v2
        keys = keys_for_development()
        public, _ = next(make_pair(1, "clean"))  # previously exposed
        statements, policy = sign_public(public, keys)
        state, p, openings = audit_v2.make_auditable(
            "reconciled", statements, policy, keys["verifier"])
        self.assertEqual(state, ADVERSE)
        self.assertTrue(audit_v2.audit_link(p, openings, "reconciled", statements, policy))
        changed = deepcopy(statements)
        changed["issuer"]["signature"] = "00"*64
        self.assertFalse(audit_v2.audit_link(p, openings, "reconciled", changed, policy))
        self.assertFalse(audit_v2.audit_link(p, openings, "self_report", statements, policy))
