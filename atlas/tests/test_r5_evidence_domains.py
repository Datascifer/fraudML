import sys,unittest
from copy import deepcopy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from atlas_systemic.evidence_domains import keys,policy_for,issue,decide,ANCHOR
from atlas_systemic.cap_evidence import expected_contexts
from atlas_systemic.r5_domains_development import inventory,statements,run
from atlas_bench.model import STRATA

class DomainTests(unittest.TestCase):
    def setUp(self):
        self.nodes=[(0,t) for t in STRATA]
        self.ks=keys();self.p=policy_for(expected_contexts(self.nodes),self.ks)
        self.rows=inventory(self.nodes)
    def d(self,scenario,method):
        return decide(self.p,statements(self.p,self.rows,scenario,self.ks),method)
    def test_shared_failure_and_scope(self):
        a=self.d("A_omits","signer_quorum")
        self.assertEqual((a.status,a.signers,a.domains),("admitted",2,1))
        self.assertEqual(self.d("A_omits","domain_quorum").status,"no_quorum")
        self.assertEqual(self.d("A_omits","anchored_signers").status,"population_mismatch")
        self.assertEqual(self.d("hidden_shared_omission","anchored_domains").status,"population_mismatch")
        self.assertEqual(self.d("hidden_shared_understatement","anchored_domains").status,"admitted")
        self.assertEqual(self.d("hidden_shared_with_anchor_omission","anchored_domains").status,"admitted")
    def test_outages_and_honest(self):
        self.assertEqual(self.d("honest","anchored_domains").domains,2)
        self.assertEqual(self.d("A_outage","signer_quorum").status,"no_quorum")
        self.assertEqual(self.d("B_outage","signer_quorum").status,"admitted")
        self.assertEqual(self.d("B_outage","anchored_domains").status,"no_quorum")
        self.assertEqual(self.d("anchor_outage","anchored_domains").status,"anchor_missing")
    def test_binding_and_duplicates(self):
        b=statements(self.p,self.rows,"honest",self.ks)
        b["a1"]["body"]["domain"]="B"
        self.assertEqual(decide(self.p,b,"domain_quorum").status,"rejected")
        b=statements(self.p,self.rows,"honest",self.ks);b["b1"]=b["a1"]
        self.assertEqual(decide(self.p,b,"domain_quorum").status,"rejected")
        with self.assertRaises(ValueError):issue(self.p,"a1",self.rows+[self.rows[-1]],self.ks["a1"])
        other=policy_for(expected_contexts(list(reversed(self.nodes))),self.ks)
        self.assertEqual(decide(other,statements(self.p,self.rows,"honest",self.ks),"anchored_domains").status,"rejected")
    def test_small_run(self):
        r=run(4);self.assertEqual(r,run(4))
        for panel,d in r["panels"].items():
            n=d["networks"]
            self.assertEqual(d["cap_results"]["honest"]["anchored_domains"]["amounts_exact"],n)
            self.assertEqual(d["cap_results"]["A_omits"]["signer_quorum"]["admitted"],n)
            self.assertEqual(d["cap_results"]["A_omits"]["anchored_domains"].get("admitted",0),0)
            for s,ms in d["loss_results"].items():
                for m,ps in ms.items():
                    for p,v in ps.items():
                        self.assertEqual(v["views"],sum(v.get(k,0) for k in ("finite","unbounded","unavailable")))
                        self.assertEqual(v["views"],sum(v["threshold"][k] for k in ("above","at_most","indeterminate","unavailable")))

if __name__=="__main__":unittest.main()
