"""M5 benchmark and M6/M7 exploratory paired development study.

No confirmatory data. Value aggregation is attested by the same trusted
adapter in both modes; the proof checks only the finite aggregate sign.
"""
from collections import Counter, defaultdict
from statistics import median, stdev, mean
from time import perf_counter
import json, math, platform, resource, argparse, hashlib
from pathlib import Path
from atlas_bench.generator import make_pair
from atlas_bench.model import STRATA, canonical, digest
from atlas_bench.validation import validate_case
from atlas_constraints.engine import evaluate_issuer, FAVORABLE, ADVERSE, INSUFFICIENT
from atlas_constraints.qa import reference
from atlas_evidence.fixtures import keys_for_development, sign_public
from atlas_evidence.signing import verify_statement
from atlas_evidence.reconcile import evaluate
from .proof import prove,verify_proof

MODES=("self_report","reconciled")
def call_mode(mode, statements,policy,keys):
    if mode=="self_report":
        try:
            issuer=verify_statement("issuer",statements["issuer"],policy)
            a=evaluate_issuer(issuer,policy["context"])["comparisons"]["reserve_coverage"]
        except (ValueError,TypeError,KeyError):return INSUFFICIENT,None
        state=a["state"]
    else:
        gate=evaluate(statements,policy)
        state=gate["claims"]["reserve_coverage"]["state"]
        if state==INSUFFICIENT:return state,None
        a=gate["arithmetic"]["comparisons"]["reserve_coverage"]
    if state==INSUFFICIENT:return state,None
    left,right=(a["resources"]["lower"],a["obligations"]["upper"]) if state==FAVORABLE else (
        a["resources"]["upper"],a["obligations"]["lower"])
    binding={"scope":digest(policy["context"]),"policy":digest(policy),"input":digest(statements),
             "mode":mode,"predicate":"reserve_coverage","direction":state}
    t=perf_counter();p=prove(left,right,binding,keys["verifier"]);gen=perf_counter()-t
    t=perf_counter();ok=verify_proof(p,binding,policy["keys"]["verifier"]);ver=perf_counter()-t
    if not ok:raise AssertionError("valid proof rejected")
    return state,{"proof_bytes":len(canonical(p)),"prove_ms":gen*1000,"verify_ms":ver*1000}

def summarize(values):
    x=sorted(values)
    return {"n":len(x),"median":median(x),"p95_nearest_rank":x[math.ceil(.95*len(x))-1],"min":x[0],"max":x[-1]} if x else None

def pilot_seed(root,index):
    if type(root) is not bytes or len(root)!=32 or type(index) is not int or index<0:raise ValueError("pilot root/index")
    return 2**256+int.from_bytes(hashlib.sha256(b"ATLAS-PILOT-V1"+root+index.to_bytes(8,"big")).digest(),"big")

def study(seeds,pilot_root=None):
    if not 1<=seeds<=64:raise ValueError("development-only range 1..64")
    keys=keys_for_development();counts=defaultdict(Counter);clean=defaultdict(Counter)
    metrics=defaultdict(lambda:defaultdict(list));paired=[];clean_delta=[]
    for index in range(seeds):
        seed=pilot_seed(pilot_root,index) if pilot_root is not None else index
        diffs=[]
        for k,stratum in enumerate(STRATA):
            public,oracle=list(make_pair(seed,stratum))[(index+k)%3]
            if pilot_root is not None:oracle["partition"]="pilot"
            statements,policy=sign_public(public,keys)
            result={m:call_mode(m,statements,policy,keys) for m in MODES}
            validate_case(public,oracle,allow_pilot=pilot_root is not None)
            a,l=reference(oracle["truth"])["reserve_coverage"];good=a>=l
            y={}
            for m,(state,timing) in result.items():
                c=counts[m];c[state]+=1;c["false_favorable"]+=state==FAVORABLE and not good
                c["false_adverse"]+=state==ADVERSE and good
                y[m]=int(state==FAVORABLE and not good)
                if timing:
                    for field,v in timing.items():metrics[m][field].append(v)
                if stratum=="clean":
                    clean[m][state]+=1
            diffs.append(y["reconciled"]-y["self_report"])
            if stratum=="clean":
                clean_delta.append(int(result["reconciled"][0]!=INSUFFICIENT)-int(result["self_report"][0]!=INSUFFICIENT))
        paired.append(mean(diffs))
    def stats(v):
        return {"mean":mean(v),"sd":stdev(v) if len(v)>1 else None,"n":len(v)}
    return {"status":"independent_seed_pilot_not_confirmatory" if pilot_root is not None else "exploratory_development_only",
            "pilot_root_revealed_after_run":pilot_root.hex() if pilot_root is not None else None,
            "pilot_root_sha256":hashlib.sha256(pilot_root).hexdigest() if pilot_root is not None else None,"seed_clusters":seeds,"case_views":seeds*4,
            "selection":"one view per stratum per seed, regime index (index+stratum_index)%3; pilot seed domain >= 2^256" if pilot_root is not None else "one view per stratum per seed, regime index (seed+stratum_index)%3; public M2 roots",
            "states":{m:dict(c) for m,c in counts.items()},"clean":{m:dict(c) for m,c in clean.items()},
            "pair_false_favorable_delta":stats(paired),"pair_clean_directional_coverage_delta":stats(clean_delta),
            "timings":{m:{k:summarize(v) for k,v in fields.items()} for m,fields in metrics.items()},
            "process_max_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            "platform":platform.platform(),"python":platform.python_version(),
            "limitations":"no holdout, no unsupported label or H1, trusted aggregate attestation, no record circuit; pilot not confirmatory" if pilot_root is not None else "no holdout, no independent pilot, no unsupported label or H1, trusted aggregate attestation, no record circuit"}
if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--seeds",type=int,default=32)
    ap.add_argument("--pilot-root-file",type=Path);ap.add_argument("--commitment",type=Path)
    a=ap.parse_args();root=None
    if a.pilot_root_file:
        if not a.commitment:raise ValueError("pilot requires commitment")
        root=a.pilot_root_file.read_bytes();plan=json.loads(a.commitment.read_text())
        if plan["root_sha256"]!=hashlib.sha256(root).hexdigest() or plan["seed_clusters"]!=a.seeds:
            raise ValueError("pilot root/count differs from commitment")
    elif a.commitment:raise ValueError("missing pilot root")
    print(json.dumps(study(a.seeds,root),indent=2,sort_keys=True))
