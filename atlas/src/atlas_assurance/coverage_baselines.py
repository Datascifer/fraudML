"""Development-only matched-count thinning for R2.

Use only candidate directions and public case IDs to select the same number
of directions as the reconciled gate. Unlike joint-directional comparisons,
these include cases where the gate abstains. No oracle-guided selection.
Thinning is an unoptimized negative control, not a competitive risk ranker.
"""
from hashlib import sha256
from fractions import Fraction
from statistics import median

from atlas_bench.generator import cases
from atlas_bench.model import canonical
from atlas_bench.validation import validate_case
from atlas_evidence.fixtures import sign_public, keys_for_development
from atlas_proofs.audit import selection
from .comparators import independent_comparison, record
from .reference import INSUFFICIENT, reference
from collections import Counter

ROUNDS = 32


def thin(directions, target, salt):
    """Return case IDs only; input is (case ID, direction), never labels."""
    if type(target) is not int or not 0<=target<=len(directions):
        raise ValueError("infeasible target coverage")
    ids=[case_id for case_id,state in directions if state!=INSUFFICIENT]
    if len(ids)!=len(directions) or len(set(ids))!=len(ids):
        raise ValueError("expected unique directional views")
    return set(sorted(ids,key=lambda i:(sha256(canonical(
        ["atlas-r2-thinning-v1",salt,i])).digest(),i))[:target])


def _selection(mode, statements, policy):
    try:
        state,selected=selection(mode,statements,policy)
        return state, selected[:2] if selected is not None else None
    except (TypeError,KeyError,ValueError,OverflowError):
        return INSUFFICIENT,None


def _independent(statements,policy):
    try:
        a=independent_comparison(statements,policy)
        state=a["state"]
        if state==INSUFFICIENT:return state,None
        return state, ((a["resources"]["lower"],a["obligations"]["upper"])
                       if state=="FAVORABLE" else
                       (a["resources"]["upper"],a["obligations"]["lower"]))
    except (TypeError,KeyError,ValueError,OverflowError):
        return INSUFFICIENT,None


def margin_rank(points,target):
    """Choose most separated relative endpoints, no truth or learned score."""
    if type(target) is not int or not 0<=target<=len(points):
        raise ValueError("infeasible target")
    if len({i for i,_ in points})!=len(points):
        raise ValueError("duplicate case ID")
    def score(row):
        i,(left,right)=row
        if not all(type(x) is int and x>=0 for x in (left,right)):
            raise ValueError("finite nonnegative endpoint required")
        return (-Fraction(abs(left-right),max(1,left+right)),i)
    return {i for i,_ in sorted(points,key=score)[:target]}


def run(seed_count=64):
    if type(seed_count) is not int or not 1<=seed_count<=64:
        raise ValueError("public development seeds 1..64 only")
    keys=keys_for_development()
    predictions={}
    endpoints={}
    references={}
    for public,oracle in cases(seed_count):
        statements,policy=sign_public(public,keys)
        case_id=public["case_id"]
        evaluated={
            "signed_issuer":_selection("self_report",statements,policy),
            "signed_independent":_independent(statements,policy),
            "signed_reconciled":_selection("reconciled",statements,policy)}
        predictions[case_id]={m:s for m,(s,_) in evaluated.items()}
        endpoints[case_id]={m:e for m,(_,e) in evaluated.items()}
        validate_case(public,oracle)
        references[case_id]=reference(public,oracle)
    counts={}
    for method in ("signed_issuer","signed_independent","signed_reconciled"):
        c=Counter()
        for case_id,states in predictions.items():
            record(c,states[method],references[case_id])
        counts[method]=dict(c)
    target=counts["signed_reconciled"]["directional"]
    baselines={}
    for method in ("signed_issuer","signed_independent"):
        directions=[(case_id,states[method]) for case_id,states in predictions.items()
                    if states[method]!=INSUFFICIENT]
        if len(directions)<target:
            baselines[method]={"status":"infeasible","available_directions":len(directions)}
            continue
        results=[]
        for salt in range(ROUNDS):
            chosen=thin(directions,target,salt)
            c=Counter()
            for case_id,states in predictions.items():
                state=states[method] if case_id in chosen else INSUFFICIENT
                record(c,state,references[case_id])
            assert c["directional"]==target
            results.append(dict(c))
        summary={k:{"min":min(r[k] for r in results),
                    "median":median(r[k] for r in results),
                    "max":max(r[k] for r in results)}
                 for k in ("economic_false","unsupported","supported_direction",
                           "appropriate_abstention","missed_supported_direction")}
        margin_chosen=margin_rank([(i,endpoints[i][method]) for i,_ in directions],target)
        margin_counts=Counter()
        for case_id,states in predictions.items():
            record(margin_counts,states[method] if case_id in margin_chosen else INSUFFICIENT,
                   references[case_id])
        assert margin_counts["directional"]==target
        baselines[method]={"status":"matched","available_directions":len(directions),
                           "relative_margin_rank_counts":dict(margin_counts),
                           "directional_per_round":target,"summary_counts":summary,
                           "rounds":[{"salt":i,**{k:r[k] for k in summary}}
                                     for i,r in enumerate(results)]}
    return {"status":"development_only","confirmatory":False,
            "seed_clusters":seed_count,"views":len(predictions),"thinning_rounds":ROUNDS,
            "target_directional":target,"original_counts":counts,"baselines":baselines,
            "selection":"global matched directional count, fixed public case ID hash ordering, no oracle-based selection",
            "margin_rank":"descending abs(left-right)/max(1,left+right), exact rational comparison, public ID tie-break",
            "limitations":"unoptimized thinning and heuristic margin ranking; repeated salts on same data are not independent samples or CIs; target count post-selected, no prospective equal-coverage threshold"}


if __name__=="__main__":
    import json
    print(json.dumps(run(),indent=2,sort_keys=True))
