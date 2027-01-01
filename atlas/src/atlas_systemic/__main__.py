import json,argparse
from pathlib import Path
from .clearing import stress,clear
from .history import retrospective,linked_scenarios
from atlas_proofs.proof import prove,verify_proof
from atlas_evidence.fixtures import keys_for_development,fixture_policy
from atlas_bench.model import digest,context,canonical
def run(qa):
    rows=stress()
    # Selected proof of outside claims >= paid in a small integral case only.
    w=[[0,10],[0,0]];o=[10,10];x=[0,10];r=clear(w,o,x)
    total=sum(o);paid=r["outside_paid"]
    if paid.denominator!=1:raise AssertionError("point case not integral")
    keys=keys_for_development();policy=fixture_policy(context("network-example"),keys)
    b=dict(scope=digest(policy["context"]),policy=digest(policy),input=digest([w,o,x]),mode="outside_shortfall",
           predicate="outside_shortfall",direction="FAVORABLE")
    p=prove(total,int(paid),b,keys["verifier"])
    if not verify_proof(p,b,policy["keys"]["verifier"]):raise AssertionError("proof failure")
    return {"m8":{"status":"exact_restricted_regular_synthetic","checked_cases":len(rows),"rows":rows,
                  "selected_proof":{"verified":True,"bytes":len(canonical(p)),"statement":"attested aggregate outside claims >= paid; no fixed-point proof"}},
            "m9":{"observed":retrospective(qa),"scenarios":linked_scenarios(),"status":"partial_retrospective_no_raw_reprocessing"}}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--qa",type=Path,required=True)
    print(json.dumps(run(json.loads(p.parse_args().qa.read_text())),sort_keys=True,indent=2))
