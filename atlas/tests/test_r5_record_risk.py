import sys,unittest
from itertools import product
from pathlib import Path
from fractions import Fraction
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from atlas_systemic.r5_record_linkage_development import run,fixtures,bundle_for
from atlas_systemic.record_risk import aggregate,fixture_rows,check_witness,rational,produce,verify_authorized,parse_rational
from atlas_systemic.clearing import clear,exhaustive

class RecordRiskTests(unittest.TestCase):
    def test_full_adversarial_matrix(self):
        result=run()
        self.assertEqual(result["rejection_count"],27)
        self.assertTrue(result["honest_link_valid"])
        self.assertTrue(result["hidden_shared_fault_negative_control"]["authorized_link_accepted"])
        self.assertEqual(result["fractional_loss_threshold_checks"],{"3":"ADVERSE","4":"FAVORABLE"})
    def test_exact_witness_independent_reference_grid(self):
        # Enumerate 1296 finite two-node cases, including asymmetric/fractional.
        checked=0
        for a,b in product(range(3),repeat=2):
            w=[[0,a],[b,0]]
            for x in product(range(4),repeat=2):
                for o in product(range(1,4),repeat=2):
                    rows=fixture_rows(w,o,x)
                    self.assertEqual(aggregate(rows,2),(w,list(o),list(x)))
                    ps=exhaustive(w,o,x)
                    self.assertEqual(check_witness(w,o,x,[rational(v) for v in ps]),clear(w,o,x)["outside_shortfall"])
                    changed=[rational(v) for v in ps];changed[0]=rational(ps[0]+1)
                    with self.assertRaises(ValueError):check_witness(w,o,x,changed)
                    checked+=1
        self.assertEqual(checked,1296)
    def test_rational_validation(self):
        self.assertEqual(parse_rational([10,3]),Fraction(10,3))
        for bad in ([2,2],[1,0],[-1,1],[True,1],[1,2**2050],[1.0,2]):
            with self.assertRaises(ValueError):parse_rational(bad)
    def test_missing_amount_signer_but_robust_group(self):
        p,ks,rows=fixtures();b=bundle_for(p,ks,rows);del b["a2"]
        a=produce(p,b,ks["reviewer"])
        self.assertTrue(verify_authorized(p,b,a))
        del b["b1"]
        self.assertFalse(verify_authorized(p,b,a))
