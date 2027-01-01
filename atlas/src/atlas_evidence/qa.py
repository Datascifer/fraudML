"""Development-only M4 replay, exact reference, and conflict statistics."""
from collections import Counter, defaultdict
from pathlib import Path
from itertools import zip_longest
from atlas_bench.generator import cases
from atlas_bench.validation import json_lines, validate_bundle, validate_case
from atlas_constraints.qa import reference
from .fixtures import keys_for_development, sign_public
from .reconcile import issue_receipt, replay_receipt, PREDICATES
from atlas_constraints.engine import FAVORABLE, ADVERSE, INSUFFICIENT
from atlas_bench.model import canonical


def factual_sign(truth, name):
    if name=="prefix_liquidity":
        return all(a>=l for a,l in truth[name])
    a,l=truth[name]
    return a>=l


def update(counter, state, good):
    counter[state]+=1
    counter["false_favorable"]+=state==FAVORABLE and not good
    counter["false_adverse"]+=state==ADVERSE and good


def run(pairs, seeds, source):
    keys=keys_for_development()
    gated=defaultdict(lambda:defaultdict(Counter))
    arithmetic=defaultdict(lambda:defaultdict(Counter))
    corrupt=defaultdict(lambda:defaultdict(Counter))
    strata=defaultdict(lambda:defaultdict(Counter))
    status=defaultdict(Counter)
    conflicts=defaultdict(Counter)
    reasons=defaultdict(Counter)
    receipt_sizes=[]
    counts=Counter()
    for public,oracle in pairs:
        # Sign and evaluate without oracle. QA afterwards labels and compares.
        statements,policy=sign_public(public,keys)
        receipt,detail=issue_receipt(statements,policy,keys["verifier"])
        check=replay_receipt(receipt,statements,policy)
        if canonical(check)!=canonical(detail):
            raise AssertionError("receipt reproduction failed")
        receipt_sizes.append(len(canonical(receipt)))
        validate_case(public,oracle)
        truth=reference(oracle["truth"])
        regime=oracle["regime"]
        counts[regime]+=1
        status[regime].update(f"{r}:{s}" for r,s in detail["source_status"].items())
        status[regime]["escalations"]+=detail["escalate"]
        status[regime]["cases_with_conflict"]+=bool(detail["disputes"])
        conflicts[regime].update(detail["disputes"])
        for name in PREDICATES:
            c=detail["claims"][name]
            good=factual_sign(truth,name)
            update(gated[regime][name],c["state"],good)
            update(arithmetic[regime][name],c["conditional"],good)
            if name=="reserve_coverage":
                update(strata[regime][oracle["stratum"]],c["state"],good)
            if regime=="corrupt":
                update(corrupt[oracle["source_corruption"]][name],c["state"],good)
            reasons[regime].update(c["reasons"])
            if regime in ("trusted","missing") and ((c["state"]==FAVORABLE and not good) or (c["state"]==ADVERSE and good)):
                raise AssertionError("trusted/missing directional misclassification")
            if regime=="missing" and c["state"]!=INSUFFICIENT:
                raise AssertionError("missing source did not abstain")
            if detail["disputes"] and c["state"]!=INSUFFICIENT:
                raise AssertionError("conflict did not freeze claim")
    n=sum(counts.values())
    if n!=12*seeds or any(v!=4*seeds for v in counts.values()):
        raise AssertionError("case cardinality")
    def nest(x): return {r:{p:dict(c) for p,c in m.items()} for r,m in x.items()}
    return {"status":"pass_development_qa","source":source,"seed_clusters":seeds,
            "case_views":n,"counts":dict(counts),"receipts_verified_and_replayed":n,
            "receipt_bytes_min":min(receipt_sizes),"receipt_bytes_max":max(receipt_sizes),
            "gated":nest(gated),"post_admission_arithmetic_only":nest(arithmetic),
            "corrupt_gated_by_mode":nest(corrupt),"reserve_gated_by_stratum":nest(strata),"source_status":{r:dict(c) for r,c in status.items()},
            "conflict_record_counts":{r:dict(c) for r,c in conflicts.items()},
            "reason_claim_counts":{r:dict(c) for r,c in reasons.items()},
            "interpretation":"public deterministic test keys; all sources including corrupt signed; not proof or H1; development only; stress overlaps 64 seeds"}


def from_bundle(path):
    path=Path(path)
    report=validate_bundle(path)
    return run(zip_longest(json_lines(path/"inputs.jsonl"),json_lines(path/"oracle.jsonl")),
               report["independent_seed_clusters"],"validated_m2_bundle")


def from_generator(n):
    return run(cases(n),n,"m2_generator_stress")
