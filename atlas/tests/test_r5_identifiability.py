import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from atlas_systemic.identifiability import identify
from atlas_systemic.provenance_graph import Graph
from atlas_systemic.r5_identification_development import GRAPHS
from atlas_systemic.clearing import clear

class IdentificationTests(unittest.TestCase):
    def test_ambiguous_worlds_and_informative_cap(self):
        w=[[0,4],[4,0]];x=[5,5];lo=[5,5]
        r=identify(w,x,lo,[None,5],0)
        self.assertEqual(r.classification,"not_identified")
        self.assertEqual(r.loss.lower,0);self.assertIsNone(r.loss.upper)
        self.assertGreater(clear(w,r.opposing_world,x)["outside_shortfall"],0)
        self.assertEqual(identify(w,x,lo,lo,0).classification,"identified_at_most")
        self.assertEqual(identify(w,[0,0],lo,lo,0).classification,"identified_above")
    def test_invalid(self):
        for lo,hi in [([0,1],[1,1]),([1,1],[0,1]),([True,1],[1,1]),([1,1],[1.5,1])]:
            with self.assertRaises(ValueError):identify([[0,1],[1,0]],[1,1],lo,hi,1)

class GraphTests(unittest.TestCase):
    def test_common_and_multi_parent(self):
        s=Graph.from_mapping(GRAPHS["separate"])
        self.assertEqual(s.minimum_cover(("a1","a2")),("A",))
        self.assertTrue(s.robust(("a1","b1"),1))
        for name in ("shared","multi_parent"):
            g=Graph.from_mapping(GRAPHS[name])
            self.assertFalse(g.robust(("a1","b1"),1))
        self.assertEqual(Graph.from_mapping(GRAPHS["anchor_shared"]).minimum_cover(("a1","b1","anchor")),("common",))
        self.assertIsNone(Graph.from_mapping(GRAPHS["unknown"]).minimum_cover(("a1","b1")))
    def test_invalid_edges_and_cycles(self):
        for graph in ({"a":["b"]},{"a":["a"]},{"a":["b","c"],"b":None,"c":["a"]},{"a":["b","b"],"b":[]}):
            with self.assertRaises(ValueError):Graph.from_mapping(graph)
