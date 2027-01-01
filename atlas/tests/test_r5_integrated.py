"""Integrated method composition and matched development result accounting."""
import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from atlas_systemic.r5_integrated_development import compose,METHODS,SCENARIOS
from atlas_systemic.evidence_bounds import Interval

class IntegratedTests(unittest.TestCase):
    def test_compose_explicit_unavailable_and_unbounded(self):
        self.assertEqual(compose([(Interval(1,3),"capped"),(Interval(2,4),"capped")]),(Interval(1,4),"capped"))
        self.assertEqual(compose([(Interval(1,None),"uncapped"),(Interval(0,4),"uncapped")]),(Interval(0,None),"uncapped"))
        self.assertEqual(compose([(None,"population_mismatch")]*2),(None,"population_mismatch"))
        with self.assertRaises(AssertionError):compose([(None,"capped"),(Interval(1,9),"capped")])
        with self.assertRaises(AssertionError):compose([(None,"rejected"),(None,"inconsistent")])

    def test_persisted_integrated_results(self):
        path=Path(__file__).resolve().parents[1]/"research/R5_INTEGRATED_RESULTS.json"
        r=json.loads(path.read_text())
        self.assertFalse(r["fresh_pilot"])
        self.assertFalse(r["confirmatory"])
        self.assertEqual(r["candidate_topologies"],43)
        for panel,d in r["panels"].items():
            for s in SCENARIOS:
                for pat,methods in d["results"][s].items():
                    self.assertEqual(set(methods),set(METHODS))
                    for m,c in methods.items():
                        n=d["networks"]*3
                        self.assertEqual(c["views"],n)
                        self.assertEqual(c["views"],c.get("finite",0)+c.get("unbounded",0)+c.get("unavailable",0))
                        self.assertLessEqual(c.get("miss_native",0),c.get("miss_any_candidate",0))
                        t=c["threshold_all_candidates"]
                        self.assertEqual(n,sum(t[v] for v in ("above","at_most","indeterminate","unavailable")))
                        if s=="honest" and m in ("anchored_grid","anchored_two","refined_aggregate_two"):
                            self.assertEqual(c.get("miss_native",0),0)
                        if s=="hidden_shared_omission" and m.startswith("anchored"):
                            self.assertEqual(c.get("population_mismatch",0),n)
        for regime,methods in r["prior_aggregate_proof_diagnostic"].items():
            for c in methods.values():
                self.assertEqual(c["signed_directional"],c["verified_directional"])
                self.assertEqual(c["audited_directional"],c["verified_directional"])

if __name__=="__main__":unittest.main()
