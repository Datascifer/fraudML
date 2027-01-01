"""R5 conditional bounds and development-only integration."""
import sys
import unittest
from fractions import Fraction as F
from itertools import product
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from atlas_systemic.evidence_bounds import Interval,point,positive_outside,shocked,bounds,envelope
from atlas_systemic.clearing import clear,exhaustive
from atlas_systemic.r5_development import (public_intervals,network,run,
                                         UNKNOWN,Metrics,decimal_cents)
from atlas_bench.generator import make_pair
from atlas_evidence.fixtures import keys_for_development,sign_public


class EvidenceBoundsTests(unittest.TestCase):
    def test_independent_no_edges_exact(self):
        w=[[0,0],[0,0]]
        x=[Interval(2,4),Interval(1,3)]
        o=[Interval(5,6),Interval(2,4)]
        self.assertEqual(bounds(w,x,o),Interval(1,7))

    def test_all_integer_grid_extrema_at_corners(self):
        # Exhaust independently of the corner rule, including asymmetric exposures.
        for w in ([[0,3],[1,0]],[[0,0],[2,0]],[[0,1],[4,0]]):
            x=[Interval(0,4),Interval(1,3)]
            o=[Interval(1,3),Interval(2,4)]
            ys=[]
            for a,b,c,d in product(range(5),range(1,4),range(1,4),range(2,5)):
                r=clear(w,[c,d],[a,b])
                self.assertEqual(r["payments"],exhaustive(w,[c,d],[a,b]))
                ys.append(r["outside_shortfall"])
            result=bounds(w,x,o)
            self.assertEqual(result,Interval(min(ys),max(ys)))

    def test_unbounded_asset_and_liability(self):
        w=[[0,5],[2,0]]
        r=bounds(w,[Interval(0,None),point(0)],[point(5),point(3)])
        self.assertEqual(r.lower,clear(w,[5,3],[10,0])["outside_shortfall"])
        self.assertEqual(r.upper,8)
        open_o=bounds(w,[point(0),point(0)],[Interval(1,None),point(3)])
        self.assertIsNone(open_o.upper)
        self.assertEqual(open_o.lower,4)
        both=bounds(w,[Interval(0,None),point(4)],[Interval(1,None),point(3)])
        self.assertEqual(both.lower,0)
        self.assertIsNone(both.upper)

    def test_shock_positive_floor_and_envelope(self):
        self.assertEqual(shocked(Interval(2,6),4),Interval(0,2))
        self.assertEqual(shocked(Interval(2,None),4),Interval(0,None))
        self.assertEqual(positive_outside(Interval(0,None)),Interval(1,None))
        with self.assertRaises(ValueError):positive_outside(point(0))
        with self.assertRaises(ValueError):bounds([[0,1],[1,0]],[point(1),point(1)],
                                                   [Interval(0,1),point(2)])
        with self.assertRaises(ValueError):Interval(4,3)
        with self.assertRaises(ValueError):Interval(True,2)
        self.assertEqual(envelope([Interval(1,5),Interval(2,6)]),Interval(1,6))
        self.assertEqual(envelope([Interval(1,5),Interval(2,None)]),Interval(1,None))
        self.assertFalse(Interval(1,2).encloses(Interval(1,None)))

    def test_known_topology_nominal_margins(self):
        for dense in (False,True):
            w=network(dense)
            self.assertTrue(all(sum(r)==15_000_000 for r in w))
            self.assertTrue(all(sum(w[i][j] for i in range(4))==15_000_000 for j in range(4)))
            self.assertTrue(all(w[i][i]==0 for i in range(4)))

    def test_missing_registry_role_local_preserves_custody(self):
        keys=keys_for_development()
        views=list(make_pair(0,"clean"))
        p,o=next((p,o) for p,o in views if o["regime"]=="missing")
        s,policy=sign_public(p,keys)
        r=public_intervals(s,policy)
        self.assertIsNotNone(r["issuer_point"])
        self.assertEqual(r["strict_node"],UNKNOWN)
        self.assertEqual(r["role_local"][0],r["independent_signed"][0])
        self.assertIsNotNone(r["role_local"][0].upper)
        self.assertIsNone(r["role_local"][1].upper)
        # Invalid issuer authentication cannot enable new role-local directions.
        s["issuer"]["signature"]="00"*64
        r=public_intervals(s,policy)
        self.assertIsNone(r["issuer_point"])
        self.assertEqual(r["role_local"],UNKNOWN)

    def test_summary_rounding_large_rational(self):
        self.assertEqual(decimal_cents(F(1,2_000_000)),"0.000000")
        self.assertEqual(decimal_cents(F(3,2_000_000)),"0.000002")
        self.assertEqual(decimal_cents(F(10**5000+1,10**5000+3)),"1.000000")
        self.assertEqual(decimal_cents(F(2,3)),"0.666667")

    def test_metrics_truth_and_reference_separate(self):
        m=Metrics()
        m.add(Interval(1,2),F(2),Interval(0,3))
        m.add(Interval(0,None),F(2),Interval(0,None))
        m.add(None,F(2),Interval(0,3))
        d=m.summary()
        self.assertEqual(d["views"],3)
        self.assertEqual(d["contains_truth"],2)
        self.assertEqual(d["not_enclosing_reference"],1)
        self.assertEqual(d["unavailable"],1)

    def test_small_deterministic_run_and_all_reference_bounds(self):
        r=run(2)
        self.assertEqual(r,run(2))
        self.assertEqual(r["known_topology_views"],96)
        self.assertEqual(r["two_topology_set_views"],48)
        self.assertFalse(r["confirmatory"])
        for key in ("known_topology","two_topology_envelope"):
            for methods in r[key].values():
                ref=methods["oracle_reference"]
                self.assertEqual(ref["contains_truth"],ref["views"])
                for d in methods.values():
                    self.assertEqual(d["available"]+d["unavailable"],d["views"])
                    self.assertEqual(d["contains_truth"]+d["does_not_contain_truth"],d["available"])
                    self.assertEqual(d["finite"]+d["unbounded_upper"],d["available"])
        self.assertEqual(sum(v["views"] for v in r["role_local_vs_strict"].values()),96)
        self.assertEqual(sum(v["oracle_reference"]["views"] for v in r["by_corruption"].values()),32)
        with self.assertRaises(ValueError):run(65)
