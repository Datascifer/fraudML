import sys,unittest
from pathlib import Path
from copy import deepcopy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from atlas_proofs.proof import prove,verify_proof
from atlas_proofs.group import ORDER,scalar
from atlas_evidence.fixtures import keys_for_development,fixture_policy
from atlas_bench.model import context
class ProofTests(unittest.TestCase):
    def setUp(self):
        self.keys=keys_for_development();self.key=self.keys["verifier"]
        self.pub=fixture_policy(context("x"),self.keys)["keys"]["verifier"]
        self.binding=dict(scope="0"*64,policy="1"*64,input="2"*64,mode="self_report",predicate="reserve_coverage",direction="FAVORABLE")
    def test_equality_max_and_adverse(self):
        for x,y,d in [(0,0,"FAVORABLE"),(10**19,1,"FAVORABLE"),(10,11,"ADVERSE")]:
            b=dict(self.binding,direction=d);p=prove(x,y,b,self.key);self.assertTrue(verify_proof(p,b,self.pub))
    def test_false_and_domain(self):
        for x,y in [(0,1),(-1,0),(True,0),(10**19+1,0)]:
            with self.assertRaises(ValueError):prove(x,y,self.binding,self.key)
    def test_tamper_replay_and_wrong_key(self):
        p=prove(20,19,self.binding,self.key)
        self.assertFalse(verify_proof(p,dict(self.binding,input="3"*64),self.pub))
        self.assertFalse(verify_proof(p,self.binding,fixture_policy(context("x"),self.keys)["keys"]["issuer"]))
        for change in ("scalar","point","length","signature"):
            q=deepcopy(p)
            if change=="scalar":q["ranges"][0][0][1]=ORDER.to_bytes(32,"little").hex()
            elif change=="point":q["ranges"][0][0][0]="ff"*32
            elif change=="length":q["ranges"][0].pop()
            else:q["statement"]["signature"]="0"*128
            self.assertFalse(verify_proof(q,self.binding,self.pub))
    def test_randomized_and_commitment_link(self):
        p=prove(5,4,self.binding,self.key);q=prove(5,4,self.binding,self.key)
        self.assertNotEqual(p,q)
        p["ranges"][2]=q["ranges"][2]
        self.assertFalse(verify_proof(p,self.binding,self.pub))
    def test_pilot_domain_opt_in(self):
        from atlas_proofs.experiment import pilot_seed
        from atlas_bench.generator import make_pair
        from atlas_bench.validation import validate_case
        seed=pilot_seed(bytes(32),0)
        self.assertGreaterEqual(seed,2**256)
        self.assertNotEqual(seed,pilot_seed(bytes(32),1))
        p,o=next(make_pair(seed,"clean"));o["partition"]="pilot"
        with self.assertRaises(ValueError):validate_case(p,o)
        validate_case(p,o,allow_pilot=True)
