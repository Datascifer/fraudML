import json
import sys
import unittest
from fractions import Fraction as F
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from atlas_assurance.r32_design import (Cluster, Gate, exact_probabilities,
                                        omission_bounds, hypothetical_report)
from atlas_assurance.calibration import Candidate
from atlas_assurance.r32_matched_calibration import calibrate_to_strict
from atlas_assurance.reference import FAVORABLE, ADVERSE, INSUFFICIENT


class JointDesignTests(unittest.TestCase):
    def test_report_reproduction_and_nulls(self):
        r=hypothetical_report()
        self.assertEqual(r,json.loads((ROOT/"research"/"R32_HYPOTHETICAL_JOINT_DESIGN.json").read_text()))
        for law in r["laws"].values():
            for row in law["results"]:
                if any(row["null_components"]):
                    self.assertLessEqual(row["joint_pass_probability"],.05)
                self.assertLessEqual(row["joint_lower_bound_from_marginals"],row["joint_pass_probability"])
                self.assertGreaterEqual(row["joint_upper_bound_from_marginals"],row["joint_pass_probability"])
        self.assertFalse(r["sample_size_selected"])
        self.assertFalse(r["observed_data_used"])
        for row in r["laws"]["always_abstain"]["results"]:
            self.assertEqual(row["joint_pass_probability"],0)

    def test_multinomial_against_brute_ordered_sequences(self):
        atoms=(Cluster(0,12,12,0,1),Cluster(0,6,5,3,1),Cluster(3,0,0,3,0))
        weights=(2,1,1)
        gate=Gate(F(49,100),F(1,100),F(1,4),F(1,10))
        n=4
        actual=exact_probabilities(atoms,weights,n,gate)
        cutoff=gate.minimum_sums(n)
        joint=F(0); margins=[F(0)]*3
        for sequence in product(range(3),repeat=n):
            p=F(1)
            for i in sequence:
                p*=F(weights[i],sum(weights))
            passed=[sum(atoms[i].numerators[k] for i in sequence)>=cutoff[k] for k in range(3)]
            for k,ok in enumerate(passed):
                if ok: margins[k]+=p
            if all(passed): joint+=p
        self.assertTrue(0<joint<1)
        self.assertEqual(actual["joint"],joint)
        self.assertEqual(actual["marginals"],tuple(margins))

    def test_invalid_and_omission_boundaries(self):
        with self.assertRaises(ValueError): Cluster(10,0,3,0,0)
        with self.assertRaises(ValueError): Cluster(0,0,0,0,1)
        with self.assertRaises(ValueError): Gate(F(1,20),F(0),F(1,12),F(1,2))
        self.assertEqual(omission_bounds(F(1,10),0),(F(0),F(0),F(0)))
        self.assertEqual(omission_bounds(F(1,10),2),(F(1,10),F(19,100),F(1,5)))
        for p in (F(0),F(1,100),F(1,2),F(1)):
            for k in (1,5,20):
                l,m,u=omission_bounds(p,k)
                self.assertTrue(0<=l<=m<=u<=1)

    def test_calibration_exact_count_and_frozen_cutoff(self):
        rows=[(Candidate("a",FAVORABLE,0,F(1,2)),FAVORABLE),
              (Candidate("b",ADVERSE,0,F(1,5)),INSUFFICIENT),
              (Candidate("c",FAVORABLE,0,F(3,4)),INSUFFICIENT),
              (Candidate("d",INSUFFICIENT,0,None),ADVERSE)]
        result=calibrate_to_strict(rows)
        self.assertEqual(result.training_target,2)
        self.assertEqual(result.training_selected,2)
        self.assertEqual(result.select(rows[1][0]),INSUFFICIENT)
        self.assertEqual(result.select(rows[2][0]),FAVORABLE)
        self.assertEqual(result,calibrate_to_strict(reversed(rows)))
        # New fixed candidate scores transfer cutoff; not forced to target count.
        self.assertEqual(result.select(Candidate("e",ADVERSE,0,F(9,10))),ADVERSE)
        self.assertEqual(result.select(Candidate("f",FAVORABLE,0,F(1,10))),INSUFFICIENT)

    def test_calibration_saturation_duplicates_and_no_priority(self):
        c=Candidate("a",FAVORABLE,0,F(1,2))
        d=Candidate("b",INSUFFICIENT,0,None)
        r=calibrate_to_strict([(c,FAVORABLE),(d,ADVERSE)])
        self.assertEqual((r.training_target,r.training_selected,r.mode),(2,1,"all_available"))
        self.assertEqual(calibrate_to_strict([(c,INSUFFICIENT)]).mode,"none")
        for rows in ([],[(c,FAVORABLE),(c,ADVERSE)],[(Candidate("x",FAVORABLE,1,F(1,2)),FAVORABLE)]):
            with self.assertRaises(ValueError): calibrate_to_strict(rows)

    def test_review_manifest(self):
        import tempfile
        import hashlib
        from atlas_assurance.r32bd_manifest import verify
        # Verify a real snapshot explicitly; later checkouts may change docs.
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"research").mkdir()
            (root/"example").write_bytes(b"test")
            manifest={"profile":"r32bd-review-manifest-v1",
                      "files":{"example":hashlib.sha256(b"test").hexdigest()}}
            path=root/"research"/"R32BD_REVIEW_MANIFEST.json"
            path.write_text(json.dumps(manifest))
            self.assertEqual(verify(root)["matched"],1)
            (root/"example").write_bytes(b"changed")
            with self.assertRaises(ValueError): verify(root)
            manifest["files"]={"../outside":"0"*64}
            path.write_text(json.dumps(manifest))
            with self.assertRaises(ValueError): verify(root)
