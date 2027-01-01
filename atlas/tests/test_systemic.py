import sys,unittest
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from atlas_systemic.clearing import clear,exhaustive,topology,stress
from atlas_systemic.history import linked_scenarios
class SystemicTests(unittest.TestCase):
    def test_exact_clearing(self):
        w=[[0,10],[0,0]];o=[10,10];x=[10,2]
        p=clear(w,o,x)
        self.assertEqual(p["payments"],[F(10),F(7)])
        self.assertEqual(p["outside_shortfall"],8)
        self.assertEqual(p["payments"],exhaustive(w,o,x))
    def test_regular_and_invalid(self):
        for args in [([[0,1],[1,0]],[0,0],[1,1]),([[1]],[1],[1]),([[0]],[1],[1.0])]:
            with self.assertRaises(ValueError):clear(*args)
    def test_margins(self):
        for dense in (False,True):
            w,o=topology(6,dense)
            self.assertEqual([sum(r) for r in w],[60]*6)
            self.assertEqual([sum(row[j] for row in w) for j in range(6)],[60]*6)
    def test_stress_reference(self):
        self.assertEqual(len(stress()),144)
    def test_link_scenarios(self):
        r=linked_scenarios()
        self.assertEqual(len(r),8)
        self.assertEqual(r[0]["outside_shortfall_billion_model_units"],"0")
        self.assertEqual(r[4]["outside_shortfall_billion_model_units"],"0")

    def test_market_explicit_research_guard(self):
        from atlas_systemic.market_context import analyze
        with self.assertRaises(ValueError):analyze(Path("."),Path("new.json"),Path("irrelevant"),False)
