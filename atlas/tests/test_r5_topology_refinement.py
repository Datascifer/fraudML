"""Independent combinatorial enumeration and exact rational bound checks."""
import sys
import unittest
from itertools import product
from pathlib import Path
from fractions import Fraction
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from atlas_systemic.topology_grid import lattice,candidate_set
from atlas_systemic.refine_caps import refine
from atlas_systemic.coupled_caps import LiabilityCaps,GroupCap,InconsistentEvidence
from atlas_systemic.evidence_bounds import Interval,point
from atlas_systemic.clearing import clear
from atlas_systemic.r5_development import network

class TopologyTests(unittest.TestCase):
    def test_exact_lattice_against_cartesian(self):
        grid=2
        rows=[[r for r in product(range(grid+1),repeat=4) if r[i]==0 and sum(r)==grid]
              for i in range(4)]
        independent={tuple(tuple(v*7_500_000 for v in r) for r in m)
                     for m in product(*rows) if all(sum(r[j] for r in m)==grid for j in range(4))}
        self.assertEqual(set(lattice(grid)),independent)
        self.assertEqual(len(lattice(grid)),len(independent))
        self.assertTrue(all(tuple(map(tuple,network(d))) in candidate_set(2) for d in (False,True)))
        self.assertEqual(set(candidate_set(2)),independent|{tuple(map(tuple,network(d))) for d in (False,True)})
        for g in (1,2,3):
            for m in lattice(g):
                self.assertTrue(all(m[i][i]==0 and sum(m[i])==15_000_000 for i in range(4)))
                self.assertTrue(all(sum(r[j] for r in m)==15_000_000 for j in range(4)))
        for g in (0,4,True):
            with self.assertRaises(ValueError):lattice(g)

class RefinementTests(unittest.TestCase):
    def test_budgets_and_independent_grid(self):
        w=[[0,4],[4,0]];x=[Interval(2,5)]*2;o=[Interval(1,None)]*2
        caps=LiabilityCaps(12,(GroupCap((0,1),12),))
        r=[refine(w,x,o,caps,b) for b in (0,1,4,8,16)]
        self.assertEqual((r[0].interval.upper,r[0].witness),(10,8))
        for a,b in zip(r,r[1:]):
            self.assertGreaterEqual(a.interval.upper,b.interval.upper)
            self.assertLessEqual(a.witness,b.witness)
            self.assertGreaterEqual(a.gap,b.gap)
        for rr in r:
            self.assertGreaterEqual(rr.gap,0)
            self.assertEqual(rr.box_evaluations,1+2*rr.splits)
            # Independent half-cent grid including rational states.
            for a,b in product((Fraction(i,2) for i in range(2,23)),repeat=2):
                if a+b<=12:
                    for u,v in ((2,2),(2,5),(5,5)):
                        self.assertTrue(rr.interval.contains(clear(w,[a,b],[u,v])["outside_shortfall"]))
    def test_exact_and_invalid(self):
        w=[[0,4],[4,0]];x=[point(2)]*2
        rr=refine(w,x,[point(3)]*2,LiabilityCaps(6,(GroupCap((0,1),6),)),8)
        self.assertEqual(rr.gap,0)
        self.assertEqual(rr.splits,0)
        with self.assertRaises(InconsistentEvidence):
            refine(w,x,[point(4)]*2,LiabilityCaps(6,(GroupCap((0,1),6),)),8)
        with self.assertRaises(ValueError):
            refine(w,x,[point(3)]*2,LiabilityCaps(6,(GroupCap((0,1),6),)),-1)
if __name__=="__main__":unittest.main()
