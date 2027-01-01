"""R2 control-matched evaluation and authorized replay tests."""
import sys
import unittest
from copy import deepcopy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))

from atlas_bench.generator import make_pair
from atlas_bench.model import canonical
from atlas_evidence.fixtures import sign_public,keys_for_development
from atlas_proofs.audit import selection, make_auditable, audit_link
from atlas_proofs.proof import prove_with_openings, verify_proof
from atlas_proofs.group import ORDER
from atlas_assurance.comparators import evaluated, run, unsigned, participation_proxy
from atlas_assurance.reference import INSUFFICIENT


class R2Tests(unittest.TestCase):
    def setUp(self):
        self.keys = keys_for_development()
        self.public, self.oracle = next(make_pair(0,"clean"))
        self.statements, self.policy = sign_public(self.public,self.keys)
        self.mode = "self_report"
        self.state, self.selected = selection(self.mode,self.statements,self.policy)

    def test_private_opening_separate_and_replay(self):
        state,proof,openings=make_auditable(self.mode,self.statements,self.policy,self.keys["verifier"])
        self.assertEqual(state,self.state)
        self.assertEqual(set(proof),{"statement","ranges"})
        self.assertEqual(set(openings),{"left_blind","right_blind"})
        for x in openings.values():
            self.assertNotIn(x.encode(),canonical(proof))
        self.assertTrue(audit_link(proof,openings,self.mode,self.statements,self.policy))
        wrong_openings=dict(openings,left_blind="00"*32)
        # Avoid probabilistic equality with a random zero scalar.
        if wrong_openings==openings:
            wrong_openings["left_blind"]="01"+"00"*31
        self.assertFalse(audit_link(proof,wrong_openings,self.mode,self.statements,self.policy))
        self.assertFalse(audit_link(proof,dict(openings,left_blind=ORDER.to_bytes(32,"little").hex()),
                                   self.mode,self.statements,self.policy))

    def test_valid_public_proof_of_wrong_aggregate_rejected_by_audit(self):
        left,right,binding=self.selected
        # Both sides shift by a cent: true directional statement but
        # commitment not linked to the signed records. Trusted adapter signs.
        proof,openings=prove_with_openings(left+1,right+1,binding,self.keys["verifier"])
        self.assertTrue(verify_proof(proof,binding,self.policy["keys"]["verifier"]))
        self.assertFalse(audit_link(proof,openings,self.mode,self.statements,self.policy))

    def test_replay_modified_input_or_mode_fails(self):
        _,proof,openings=make_auditable(self.mode,self.statements,self.policy,self.keys["verifier"])
        other,_=next(make_pair(1,"clean"))
        statements,policy=sign_public(other,self.keys)
        self.assertFalse(audit_link(proof,openings,self.mode,statements,policy))
        self.assertFalse(audit_link(proof,openings,"reconciled",self.statements,self.policy))
        self.assertFalse(audit_link(proof,openings,"outside_shortfall",self.statements,self.policy))

    def test_unsigned_vs_signed_tamper(self):
        altered=deepcopy(self.statements)
        altered["issuer"]["signature"]="00"*64
        self.assertNotEqual(unsigned(self.public),INSUFFICIENT)
        outputs,_,_=evaluated(self.public,altered,self.policy,self.keys)
        self.assertEqual(outputs["signed_issuer"],INSUFFICIENT)
        self.assertEqual(outputs["proof_issuer"],INSUFFICIENT)
        self.assertEqual(outputs["audited_proof_issuer"],INSUFFICIENT)
        self.assertEqual(outputs["signed_reconciled"],INSUFFICIENT)

    def test_proxy_nested_population(self):
        for seed in range(12):
            public,_=next(make_pair(seed,"omission"))
            statements,policy=sign_public(public,self.keys)
            a,n=participation_proxy(statements,policy,25)
            b,m=participation_proxy(statements,policy,100)
            self.assertLessEqual(n,m)
            if a==INSUFFICIENT:self.assertEqual(b,INSUFFICIENT)

    def test_development_matched_invariants(self):
        result=run(2)
        self.assertEqual(result["views"],24)
        for method,row in result["overall"].items():
            self.assertEqual(row["views"],24,method)
            self.assertLessEqual(row["economic_false"],row["unsupported"])
            self.assertEqual(row["directional"]+row["abstention"],24)
            self.assertEqual(row["supported_direction"]+row["unsupported"],row["directional"])
        for a,b in [("signed_issuer","proof_issuer"),("signed_reconciled","proof_reconciled"),
                    ("proof_issuer","audited_proof_issuer"),
                    ("proof_reconciled","audited_proof_reconciled")]:
            self.assertEqual(result["overall"][a],result["overall"][b])
            self.assertEqual(result["matched_pairs"][a+"__"+b]["different_state"],0)
        with self.assertRaises(ValueError):run(65)

    def test_thinning_is_label_blind_and_exact(self):
        from atlas_assurance.coverage_baselines import thin,run
        directions=[(str(i),"FAVORABLE") for i in range(10)]
        self.assertEqual(len(thin(directions,3,0)),3)
        self.assertEqual(thin(directions,3,0),thin(list(reversed(directions)),3,0))
        self.assertEqual(thin(directions,0,0),set())
        with self.assertRaises(ValueError):thin(directions,11,0)
        d=run(2)
        for m,b in d["baselines"].items():
            if b["status"]=="matched":
                self.assertEqual(b["directional_per_round"],d["target_directional"])
                self.assertEqual(len(b["rounds"]),32)
