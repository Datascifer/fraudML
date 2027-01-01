"""R3 development-only protocol, score, cluster and power checks."""
from pathlib import Path
import sys
import unittest
from collections import Counter
from fractions import Fraction

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from atlas_assurance.calibration import (Candidate,calibrate,candidate,
    public_candidates,reused_development,rank_key)
from atlas_assurance.cluster_metrics import (ratio,rates,paired_cluster_counts,
    paired_bootstrap,counts)
from atlas_assurance.power_planning import (required_clusters,marginal_power,
    joint_lower_bound,scenarios)
from atlas_assurance.r3_development import run
from atlas_assurance.reference import FAVORABLE,ADVERSE,INSUFFICIENT
from atlas_bench.generator import make_pair
from atlas_evidence.fixtures import sign_public,keys_for_development


class R3Tests(unittest.TestCase):
    def test_exact_margin_ties_and_threshold(self):
        rows=[candidate(str(i),FAVORABLE,(20,10)) for i in range(10)]
        c=calibrate(rows,30)
        self.assertEqual(c.training_selected,3)
        self.assertEqual(c,calibrate(reversed(rows),30))
        chosen=[r for r in rows if c.select(r)==FAVORABLE]
        self.assertEqual(len(chosen),3)
        self.assertEqual(set(chosen),set(sorted(rows,key=rank_key,reverse=True)[:3]))
        # Apply unchanged threshold: an arbitrary future batch need not hit 30%.
        high=[candidate("new"+str(i),FAVORABLE,(100,0)) for i in range(5)]
        self.assertEqual(sum(c.select(r)==FAVORABLE for r in high),5)

    def test_zero_saturation_and_malformed(self):
        a=candidate("a",ADVERSE,(0,1))
        b=candidate("b",INSUFFICIENT,None)
        self.assertEqual(calibrate([a,b],0).select(a),INSUFFICIENT)
        c=calibrate([a,b],100)
        self.assertEqual(c.training_target,2);self.assertEqual(c.training_available,1)
        self.assertEqual(c.mode,"all_available")
        self.assertEqual(c.select(b),INSUFFICIENT)
        with self.assertRaises(ValueError):calibrate([a,a],20)
        with self.assertRaises(ValueError):candidate("x",FAVORABLE,(-1,0))
        with self.assertRaises(ValueError):Candidate("x",INSUFFICIENT,2,None)
        with self.assertRaises(ValueError):calibrate([],10)

    def test_public_tier_and_issuer_independence(self):
        keys=keys_for_development()
        for seed in range(4):
            for p,_ in make_pair(seed,"clean"):
                s,policy=sign_public(p,keys)
                cand,gate=public_candidates(p,s,policy)
                improved=cand["reconciliation_priority"]
                self.assertEqual(improved.state,cand["independent_margin"].state)
                if gate!=INSUFFICIENT:
                    self.assertEqual(improved.state,gate)
                    self.assertEqual(improved.tier,2)
                elif improved.state==INSUFFICIENT:
                    self.assertEqual(improved.tier,0)

    def test_cluster_split_and_complete_pairing(self):
        cutoffs,rows=reused_development(4)
        self.assertEqual({r["cluster"] for r in rows},{2,3})
        self.assertEqual(len(rows),24)
        self.assertTrue(all(c.training_views==24 for c in cutoffs.values()))
        groups=paired_cluster_counts(rows,["strict_reconciled","independent_margin_10"])
        self.assertEqual(len(groups),2)
        with self.assertRaises(ValueError):paired_cluster_counts(rows[:-1],["strict_reconciled"])
        with self.assertRaises(ValueError):paired_cluster_counts(rows+[rows[0]],["strict_reconciled"])
        with self.assertRaises(ValueError):reused_development(65)
        with self.assertRaises(ValueError):reused_development(3)

    def test_metric_denominators_undefined_and_exact_ratios(self):
        self.assertIsNone(ratio(0,0))
        self.assertEqual(rates({"directional":0,"views":12})["unsupported_given_direction"]["rate"],None)
        _,rows=reused_development(4)
        c=counts(rows,"strict_reconciled")
        self.assertEqual(c["reference_supported"]+c["reference_insufficient"],24)
        self.assertEqual(c["supported_direction"]+c["unsupported"],c["directional"])
        self.assertEqual(c["directional_on_supported"]+c["missed_supported"],c["reference_supported"])
        self.assertLessEqual(c["economic_false"],c["unsupported"])

    def test_bootstrap_joint_cluster_resampling_and_undefined(self):
        groups={
            0:{"a":Counter(views=12,directional=0,unsupported=0),
               "b":Counter(views=12,directional=0,unsupported=0)},
            1:{"a":Counter(views=12,directional=2,unsupported=1),
               "b":Counter(views=12,directional=2,unsupported=1)}}
        e=["unsupported_given_direction","directional_coverage"]
        r=paired_bootstrap(groups,"a","b",e,200)
        self.assertEqual(r,paired_bootstrap(groups,"a","b",e,200))
        u=r["unsupported_given_direction"]
        self.assertEqual(u["point_difference_second_minus_first"],0)
        self.assertEqual(u["resampling_p025"],0)
        self.assertEqual(u["resampling_p975"],0)
        self.assertGreater(u["undefined_replicates"],0)
        self.assertEqual(u["undefined_replicates"]+u["valid_replicates"],200)
        self.assertEqual(r["directional_coverage"]["valid_replicates"],200)

    def test_power_examples_and_union_bound(self):
        n=required_clusters(.10,.05,.05,.90)
        self.assertGreaterEqual(marginal_power(n,.10,.05,.05),.90)
        self.assertLess(marginal_power(n-1,.10,.05,.05),.90)
        self.assertAlmostEqual(joint_lower_bound(.9,.9),.8)
        self.assertEqual(joint_lower_bound(.2,.2),0)
        self.assertFalse(scenarios()["sample_size_selected"])
        with self.assertRaises(ValueError):required_clusters(.1,0,.05,.9)

    def test_r3_pipeline_reproducible(self):
        d=run(4,20)
        self.assertEqual(d,run(4,20))
        self.assertEqual(d["evaluation_views"],24)
        self.assertFalse(d["fresh_pilot"])
        self.assertFalse(d["confirmatory"])
        for k,r in d["evaluation"].items():
            self.assertEqual(r["directional_coverage"]["denominator"],24)
            self.assertEqual(r["unsupported_given_direction"]["denominator"],
                             r["directional_coverage"]["numerator"])
