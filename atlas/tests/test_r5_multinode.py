"""Development-only multi-node scenario composition and loss threshold tests."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))

from atlas_systemic.evidence_bounds import Interval,point
from atlas_systemic.r5_multinode import (PATTERNS,assignment,panels,estimate,
                                          actual,direction,ThresholdMetrics,
                                          ambiguity_example,run)


class MultiNodeTests(unittest.TestCase):
    def test_balanced_deterministic_nested_assignment(self):
        for rotation in range(4):
            for regime in ("missing","corrupt"):
                affected = []
                for n in ("one","two","four"):
                    a=assignment(f"{n}_{regime}",rotation)
                    affected.append({i for i,r in enumerate(a) if r==regime})
                self.assertEqual([len(a) for a in affected],[1,2,4])
                self.assertTrue(affected[0]<affected[1]<affected[2])
            self.assertEqual(assignment("mixed_missing_corrupt",rotation).count("missing"),1)
            self.assertEqual(assignment("mixed_missing_corrupt",rotation).count("corrupt"),1)
        for p in PATTERNS:
            self.assertEqual(len({assignment(p,i) for i in range(4)}),
                             1 if p.startswith(("all","four")) else 4)
        with self.assertRaises(ValueError):assignment("one_corrupt",4)

    def test_panel_design_and_overlap(self):
        p=panels(8)
        mixed,clean=p["mixed_strata"],p["clean_only"]
        self.assertEqual((len(mixed),len(clean)),(8,2))
        self.assertTrue(all(len({s for s,t in n})==1 for n in mixed))
        clean_nodes=[n for g in clean for n in g]
        self.assertEqual(len(clean_nodes),len(set(clean_nodes)))
        self.assertTrue(set(clean_nodes)<={n for g in mixed for n in g})
        for n in (0,3,5,68,True):
            with self.assertRaises(ValueError):panels(n)

    def test_two_unknown_nodes_and_exact_threshold(self):
        w=[[0,4],[4,0]]
        self.assertIsNone(estimate(w,[None,(point(5),point(5))],(0,0)))
        self.assertEqual(estimate(w,[(point(5),point(5))]*2,(0,0)),point(0))
        self.assertEqual(estimate(w,[(Interval(0,None),Interval(1,None))]*2,(0,0)),
                         Interval(0,None))
        self.assertEqual(estimate(w,[(point(5),point(5))]*2,(2,2)),point(4))
        self.assertEqual(actual(w,[(5,5)]*2,(2,2)),4)
        self.assertEqual(direction(Interval(4,None),3),"above")
        self.assertEqual(direction(Interval(4,None),4),"indeterminate")
        self.assertEqual(direction(Interval(2,4),4),"at_most")
        self.assertEqual(direction(None,4),"unavailable")

    def test_threshold_denominators_and_false_direction(self):
        m=ThresholdMetrics()
        m.add(point(3),[3,5],4)
        m.add(Interval(5,None),[4,5],4)
        m.add(Interval(0,None),[5],4)
        m.add(None,[0],4)
        self.assertEqual(m.summary(),dict(views=4,above=1,at_most=1,indeterminate=1,
                                          unavailable=1,false_above=1,false_at_most=1))

    def test_observational_equivalence(self):
        a=ambiguity_example()
        self.assertEqual(a["losses_exact_cents"],["0","5"])
        self.assertIsNone(a["honest_scope_bound"]["upper_cents"])

    def test_deterministic_paired_result_and_accounting(self):
        r=run(4)
        self.assertEqual(r,run(4))
        self.assertFalse(r["fresh_pilot"])
        self.assertFalse(r["confirmatory"])
        self.assertEqual(r["distinct_development_ledgers"],16)
        for p,d in r["panels"].items():
            self.assertEqual(d["known_topology_views"],d["networks"]*48)
            self.assertEqual(d["two_topology_envelope_views"],d["networks"]*24)
            for k in ("known_topology","two_topology_envelope"):
                for pat,methods in d[k].items():
                    ref=methods["oracle_reference"]
                    self.assertEqual(ref["contains_truth"],ref["views"])
                    for v in methods.values():
                        self.assertEqual(v["available"]+v["unavailable"],v["views"])
                        self.assertEqual(v["contains_truth"]+v["does_not_contain_truth"],v["available"])
                        self.assertEqual(v["finite"]+v["unbounded_upper"],v["available"])
                    if k=="known_topology" and "missing" in pat:
                        for m in ("independent_signed","strict_node","role_local","oracle_reference"):
                            self.assertEqual(methods[m]["finite"],0)
            for pat,limits in d["thresholds_known_topology"].items():
                for t,methods in limits.items():
                    for m,v in methods.items():
                        self.assertEqual(v["views"],sum(v[k] for k in
                                     ("above","at_most","indeterminate","unavailable")))
                        self.assertLessEqual(v["false_above"],v["above"])
                        self.assertLessEqual(v["false_at_most"],v["at_most"])
                        self.assertEqual(v["views"],d["networks"]*6)
                    self.assertEqual(methods["oracle_reference"]["false_at_most"],0)
                    self.assertEqual(methods["oracle_reference"]["false_above"],0)
            for pat,v in d["nested_registry_outage_checks"].items():
                self.assertEqual(v["views"],d["networks"]*6*5)
        mixed=r["panels"]["mixed_strata"]["known_topology"]
        clean=r["panels"]["clean_only"]["known_topology"]
        for pat in PATTERNS:
            self.assertEqual(mixed[pat]["issuer_point"]["available"],0)
            self.assertEqual(clean[pat]["issuer_point"]["does_not_contain_truth"],0)
            self.assertEqual(clean[pat]["issuer_point"]["point_estimates"],6)


if __name__ == "__main__":
    unittest.main()
