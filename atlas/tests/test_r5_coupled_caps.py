"""Exact capped feasible set and cap-source scope/admission regression tests."""
from copy import deepcopy
from itertools import product
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))

from atlas_bench.generator import opening_and_journal
from atlas_bench.model import STRATA
from atlas_evidence.signing import sign
from atlas_systemic.cap_evidence import (DOMAIN,development_key,public_hex,
    expected_contexts,policy_for,issue,admit,resolve,estimate_attested)
from atlas_systemic.coupled_caps import (GroupCap,LiabilityCaps,InconsistentEvidence,
    feasible,coupled_bounds)
from atlas_systemic.clearing import clear,exhaustive
from atlas_systemic.evidence_bounds import Interval,point,bounds
from atlas_systemic.r5_caps_development import run,calculate


class CoupledMathTests(unittest.TestCase):
    def test_known_coupling_and_nonsharp_gap(self):
        w=[[0,4],[4,0]]
        x=[Interval(2,5)]*2
        o=[Interval(1,None)]*2
        cap=LiabilityCaps(12,(GroupCap((0,1),12),))
        self.assertEqual(bounds(w,x,o),Interval(0,None))
        detail=coupled_bounds(w,x,o,cap)
        self.assertEqual(detail.coordinate_upper,(11,11))
        self.assertEqual(detail.max_total,12)
        self.assertEqual(detail.rectangular,Interval(0,18))
        self.assertEqual(detail.interval,Interval(0,10))
        self.assertEqual(detail.feasible_max_witness,8)
        self.assertEqual(detail.optimization_gap,2)

    def test_exhaustive_integer_grid(self):
        # Independent exact integer feasible enumeration, no use of projected box.
        for w in ([[0,3],[1,0]],[[0,0],[0,0]],[[0,1],[4,0]]):
            for total in range(3,9):
                for group_limit in (3,5,8):
                    cap=LiabilityCaps(total,(GroupCap((0,1),group_limit),))
                    o=[Interval(1,4),Interval(2,5)]
                    x=[Interval(0,2),Interval(1,3)]
                    ys=[]
                    for a,b in product(range(1,5),range(2,6)):
                        if a+b>total or a+b>group_limit:
                            continue
                        for u,v in product(range(3),range(1,4)):
                            r=clear(w,[a,b],[u,v])
                            # Cross-check clearing for every finite grid state.
                            self.assertEqual(r["payments"],exhaustive(w,[a,b],[u,v]))
                            ys.append((a,b,r["outside_shortfall"]))
                    detail=coupled_bounds(w,x,o,cap)
                    f=feasible(o,cap)
                    self.assertEqual(detail.interval.lower,min(s for a,b,s in ys))
                    self.assertGreaterEqual(detail.interval.upper,max(s for a,b,s in ys))
                    self.assertLessEqual(detail.feasible_max_witness,max(s for a,b,s in ys))
                    self.assertEqual(f.max_total,max(a+b for a,b,s in ys))
                    self.assertEqual(f.upper,(max(a for a,b,s in ys),max(b for a,b,s in ys)))

    def test_partition_and_global_binding_with_witness(self):
        cap=LiabilityCaps(11,(GroupCap((0,1),7),GroupCap((2,),6)))
        o=[Interval(2,None),Interval(1,3),Interval(1,8)]
        f=feasible(o,cap)
        self.assertEqual(f.upper,(6,3,6))
        self.assertEqual(f.max_total,11)
        for order in ((0,1,2),(2,1,0),(1,0,2)):
            witness=f.witness(order)
            self.assertEqual(sum(witness),11)
            self.assertTrue(cap.contains(witness))
        # For no available external resources all outside claims remain unpaid:
        # exact maximum total yields exact maximum modeled loss.
        r=coupled_bounds([[0,1,0],[0,0,2],[3,0,0]],[point(0)]*3,o,cap)
        self.assertEqual(r.interval,Interval(4,11))
        self.assertEqual(r.optimization_gap,0)

    def test_conflicting_or_invalid_scope(self):
        with self.assertRaises(InconsistentEvidence):
            feasible([point(3),point(3)],LiabilityCaps(5,(GroupCap((0,1),5),)))
        with self.assertRaises(InconsistentEvidence):
            feasible([point(3),point(3)],LiabilityCaps(8,(GroupCap((0,),2),GroupCap((1,),8))))
        for groups in ((GroupCap((0,1),6),GroupCap((1,),4)),(GroupCap((0,),4),)):
            with self.assertRaises(ValueError):
                feasible([Interval(1,None)]*2,LiabilityCaps(8,groups))
        with self.assertRaises(ValueError):GroupCap((0,0),5)
        with self.assertRaises(ValueError):GroupCap((True,),5)
        with self.assertRaises(ValueError):LiabilityCaps(True,(GroupCap((0,),5),))
        w=((0,4),(4,0));o=(point(4),point(4));x=(point(0),point(0))
        self.assertEqual(calculate(w,x,o,LiabilityCaps(5,(GroupCap((0,1),5),))),
                         (None,None,"inconsistent"))
        self.assertEqual(calculate(w,x,o,None)[0],point(8))


class CapAttestationTests(unittest.TestCase):
    def setUp(self):
        self.nodes=[(0,t) for t in STRATA]
        self.key=development_key()
        self.contexts=expected_contexts(self.nodes)
        self.policy=policy_for(self.contexts,"pairs",public_hex(self.key))
        self.ceils=[sum(opening_and_journal(*n)["contract_caps_cents"].values()) for n in self.nodes]
        self.statement=issue(self.policy,self.ceils,self.key)

    def test_authenticated_explicit_scope(self):
        caps=admit(self.statement,self.policy)
        truth=[sum(o["amount_cents"] for o in opening_and_journal(*n)["obligations"])
               for n in self.nodes]
        self.assertTrue(caps.contains(truth))
        self.assertEqual(caps.total,sum(self.ceils))
        self.assertEqual([g.ceiling for g in caps.groups],[sum(self.ceils[:2]),sum(self.ceils[2:])])
        self.assertEqual(resolve(None,self.policy),("absent",None))
        self.assertNotIn("node_ceilings",self.statement["body"])

    def test_tampered_replayed_wrong_authority_and_group(self):
        bad=deepcopy(self.statement)
        bad["body"]["global_ceiling_cents"]+=1
        self.assertEqual(resolve(bad,self.policy),("rejected",None))
        replay=policy_for(list(reversed(self.contexts)),"pairs",public_hex(self.key))
        self.assertEqual(resolve(self.statement,replay),("rejected",None))
        mode=policy_for(self.contexts,"individual",public_hex(self.key))
        self.assertEqual(resolve(self.statement,mode),("rejected",None))
        authority=policy_for(self.contexts,"pairs","ab"*32)
        self.assertEqual(resolve(self.statement,authority),("rejected",None))
        for mutation in ("expiry","wrong_group","bool_value","wrong_role"):
            body=deepcopy(self.statement["body"])
            if mutation=="expiry":body["expires_tick"]=101
            elif mutation=="wrong_group":body["groups"][0]["members"]=[0,2]
            elif mutation=="bool_value":body["global_ceiling_cents"]=True
            else:body["role"]="issuer"
            self.assertEqual(resolve(sign(DOMAIN,body,self.key),self.policy),("rejected",None))
        with self.assertRaises(ValueError):
            policy_for(self.contexts,"pairs",public_hex(self.key),evaluation_tick=106)

    def test_optional_cap_adapter_fails_closed(self):
        w=[[0]*4 for _ in range(4)]
        x=[point(0)]*4
        o=[Interval(1,None)]*4
        self.assertEqual(estimate_attested(w,x,o,None,self.policy),
                         (Interval(4,None),None,"absent"))
        bad=deepcopy(self.statement)
        bad["body"]["global_ceiling_cents"]+=1
        self.assertEqual(estimate_attested(w,x,o,bad,self.policy),(None,None,"rejected"))
        false=issue(self.policy,[10]*4,self.key)
        self.assertEqual(estimate_attested(w,x,[point(20)]*4,false,self.policy),
                         (None,None,"inconsistent"))
        val,detail,status=estimate_attested(w,x,o,false,self.policy)
        self.assertEqual((val,status),(Interval(4,40),"admitted"))
        self.assertEqual(detail.optimization_gap,0)

    def test_signed_false_cap_not_detected_by_signature(self):
        statement=issue(self.policy,[100]*4,self.key,numerator=3,denominator=4)
        caps=admit(statement,self.policy)
        self.assertFalse(caps.contains([100]*4))
        self.assertTrue(caps.contains([50]*4))
        self.assertEqual(resolve(statement,self.policy)[0],"admitted")


class StudyTests(unittest.TestCase):
    def test_repeat_small_and_invariants(self):
        r=run(4)
        self.assertEqual(r,run(4))
        self.assertFalse(r["fresh_pilot"])
        self.assertFalse(r["confirmatory"])
        for panel,d in r["panels"].items():
            self.assertEqual(d["known_topology_views"],d["networks"]*48)
            self.assertEqual(d["cap_fidelity"]["honest"]["certificates"],d["networks"]*3)
            self.assertEqual(d["cap_fidelity"]["honest"]["contains_true_liabilities"],d["networks"]*3)
            for mode,patterns in d["cap_modes"].items():
                for pat,methods in patterns.items():
                    for m,v in methods.items():
                        self.assertEqual(v["views"],v["available"]+v["unavailable"])
                        self.assertEqual(v["available"],v["finite"]+v["unbounded"])
                        self.assertEqual(v["available"],v["contains_truth"]+v["miss_truth"])
                        self.assertEqual(v["unavailable"],v["inconsistent"])
                        if mode=="honest" and m.startswith("role_"):
                            self.assertEqual(v["finite"],v["views"])
                        for t,mx in v["thresholds"].items():
                            self.assertEqual(mx["views"],sum(mx[k] for k in
                              ("above","at_most","indeterminate","unavailable")))


if __name__=="__main__":
    unittest.main()
