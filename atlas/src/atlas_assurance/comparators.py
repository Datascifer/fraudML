"""R2 development-only matched evaluations; evaluated paths never see oracle.

Proofs/openings are ephemeral, only aggregates reported. The participation
proxy samples registry-observed records, not a cryptographic creditor audit.
"""
from collections import Counter, defaultdict
from hashlib import sha256
from statistics import median
from time import perf_counter
import json

from atlas_bench.generator import cases
from atlas_bench.model import canonical
from atlas_bench.validation import validate_case
from atlas_constraints.engine import (
    Admission, evaluate_evidence, evaluate_issuer, INSUFFICIENT,
)
from atlas_evidence.fixtures import sign_public, keys_for_development
from atlas_evidence.signing import verify_statement, validate_policy
from atlas_proofs.audit import selection, audit_link
from atlas_proofs.proof import prove_with_openings, verify_proof
from .reference import reference, classify_output

METHODS = (
    "unsigned_issuer", "signed_issuer", "participation_proxy_25",
    "participation_proxy_100", "signed_independent", "signed_reconciled",
    "proof_issuer", "proof_reconciled", "audited_proof_issuer",
    "audited_proof_reconciled",
)
PAIRS = (
    ("unsigned_issuer", "signed_issuer"),
    ("signed_issuer", "participation_proxy_25"),
    ("signed_issuer", "participation_proxy_100"),
    ("signed_issuer", "signed_independent"),
    ("signed_independent", "signed_reconciled"),
    ("signed_issuer", "signed_reconciled"),
    ("signed_issuer", "proof_issuer"),
    ("signed_reconciled", "proof_reconciled"),
    ("proof_issuer", "audited_proof_issuer"),
    ("proof_reconciled", "audited_proof_reconciled"),
    ("proof_issuer", "proof_reconciled"),
)


def _attempt(fn):
    try:
        return fn()
    except (ValueError, TypeError, KeyError, OverflowError):
        return INSUFFICIENT


def unsigned(public):
    return _attempt(lambda: evaluate_issuer(public["issuer"], public["expected_context"])
                    ["comparisons"]["reserve_coverage"]["state"])


def independent_comparison(statements, policy):
    """Authenticated, shape-checked independent arithmetic without issuer gate."""
    validate_policy(policy)
    independent = {}
    for role in ("custody", "registry"):
        try:
            payload = verify_statement(role, statements[role], policy)
            evaluate_evidence({role:payload, ("registry" if role=="custody" else "custody"):None},
                              policy["context"], admission=Admission(role=="custody", role=="registry"))
            independent[role] = payload
        except (ValueError, TypeError, KeyError, OverflowError):
            independent[role] = None
    result = evaluate_evidence(independent, policy["context"],
                admission=Admission(independent["custody"] is not None,
                                    independent["registry"] is not None))
    return result["comparisons"]["reserve_coverage"]


def signed_independent(statements, policy):
    """Trust signed independent payloads at admitted-source face value,
    with M3 schema/interval checks but no issuer reconciliation."""
    return _attempt(lambda: independent_comparison(statements,policy)["state"])


def participation_proxy(statements, policy, percent):
    """Deterministic opt-in proxy: compare sampled *observed* signed registry
    rows against the issuer; unavailable observations give no detection.
    A non-detection does not justify any new assurance. No hidden truth used."""
    if percent not in (25,100):
        raise ValueError("unsupported proxy participation rate")
    try:
        state, _ = selection("self_report", statements, policy)
        if state == INSUFFICIENT:
            return state, 0
        issuer = verify_statement("issuer", statements["issuer"], policy)
        registry = verify_statement("registry", statements["registry"], policy)
        evaluate_evidence({"custody":None,"registry":registry}, policy["context"],
                          admission=Admission(False,True))
        rows = registry["observations"]
        if not registry["available"]:
            return state, 0
    except (ValueError, TypeError, KeyError, OverflowError):
        return INSUFFICIENT, 0
    # Nested deterministic selections, base population is observable rows.
    ranked = sorted(rows, key=lambda row: (
        sha256(canonical(["atlas-r2-proxy-v1", policy["context"]["entity_id"],
                          row["obligation_id"]])).digest(), row["obligation_id"]))
    n = len(ranked) * percent // 100
    claimed = {r["obligation_id"]:r for r in issuer["obligations"]}
    conflict = any(k["obligation_id"] not in claimed or
                   canonical(k) != canonical(claimed[k["obligation_id"]])
                   for k in ranked[:n])
    return (INSUFFICIENT if conflict else state), n


def evaluated(public, statements, policy, keys):
    """The complete evaluated path takes no oracle or labels."""
    outputs = {"unsigned_issuer":unsigned(public),
               "signed_independent":signed_independent(statements, policy)}
    participation = {}
    for rate in (25,100):
        name = f"participation_proxy_{rate}"
        outputs[name], participation[name] = participation_proxy(statements,policy,rate)
    timings = {}
    for mode, suffix in (("self_report","issuer"),("reconciled","reconciled")):
        try:
            state, selected = selection(mode, statements, policy)
        except (ValueError, TypeError, KeyError, OverflowError):
            state, selected = INSUFFICIENT, None
        outputs["signed_"+suffix] = state
        outputs["proof_"+suffix] = INSUFFICIENT
        outputs["audited_proof_"+suffix] = INSUFFICIENT
        if selected is None:
            continue
        left, right, binding = selected
        t = perf_counter()
        proof, openings = prove_with_openings(left,right,binding,keys["verifier"])
        prove_ms = 1000*(perf_counter()-t)
        t = perf_counter()
        passed = verify_proof(proof,binding,policy["keys"]["verifier"])
        verify_ms = 1000*(perf_counter()-t)
        t = perf_counter()
        linked = audit_link(proof,openings,mode,statements,policy)
        audit_ms = 1000*(perf_counter()-t)
        timings[suffix] = {"prove_ms":prove_ms,"verify_ms":verify_ms,
                           "audit_ms_including_verify_and_replay":audit_ms,
                           "proof_bytes":len(canonical(proof)),
                           "private_blinder_bundle_bytes":len(canonical(openings))}
        if passed:
            outputs["proof_"+suffix] = state
        if linked:
            outputs["audited_proof_"+suffix] = state
        if not passed or not linked:
            raise AssertionError("honest proof/link rejected")
    return outputs, participation, timings


def record(c,state,ref):
    flags = classify_output(state,ref)
    c["views"] += 1
    c[state] += 1
    c["directional"] += state != INSUFFICIENT
    for k,v in flags.items():
        c[k] += v
    c["missed_supported_direction"] += flags["abstention"] and ref.support != INSUFFICIENT
    c["supported_direction"] += state != INSUFFICIENT and state == ref.support
    c["false_favorable"] += state == "FAVORABLE" and ref.economic_truth == "ADVERSE"
    c["unsupported_favorable"] += state == "FAVORABLE" and ref.support != "FAVORABLE"


def run(seed_count=64, include_timings=False):
    if type(seed_count) is not int or not 1 <= seed_count <= 64:
        raise ValueError("public development seeds 1..64 only")
    keys = keys_for_development()
    overall = defaultdict(Counter)
    per_regime = defaultdict(lambda:defaultdict(Counter))
    clean = defaultdict(Counter)
    pair_counts = {a+"__"+b:Counter() for a,b in PAIRS}
    proof_metrics = defaultdict(lambda:defaultdict(list))
    participation_totals = Counter()
    ref_counts = Counter()
    for public,oracle in cases(seed_count):
        statements,policy = sign_public(public,keys)
        outputs,participation,timings = evaluated(public,statements,policy,keys)
        # Hidden truth is introduced only *after* all candidate outputs.
        validate_case(public,oracle)
        ref = reference(public,oracle)
        ref_counts[ref.support] += 1
        assert set(outputs)==set(METHODS)
        for m,state in outputs.items():
            record(overall[m],state,ref)
            record(per_regime[oracle["regime"]][m],state,ref)
            if oracle["stratum"]=="clean" and oracle["regime"]=="trusted":
                record(clean[m],state,ref)
        for a,b in PAIRS:
            x,y=outputs[a],outputs[b]
            c=pair_counts[a+"__"+b]
            c["views"]+=1
            c["different_state"]+=x!=y
            c["first_only_directional"]+=x!=INSUFFICIENT and y==INSUFFICIENT
            c["second_only_directional"]+=y!=INSUFFICIENT and x==INSUFFICIENT
            if x!=INSUFFICIENT and y!=INSUFFICIENT:
                c["joint_directional"]+=1
                c["joint_direction_disagreement"]+=x!=y
                for prefix,state in (("first",x),("second",y)):
                    f=classify_output(state,ref)
                    c[prefix+"_joint_economic_false"]+=f["economic_false"]
                    c[prefix+"_joint_unsupported"]+=f["unsupported"]
        participation_totals.update(participation)
        for mode,data in timings.items():
            for name,v in data.items():
                proof_metrics[mode][name].append(v)
    # Structural byte counts are deterministic, timings are a separate optional
    # observed local measurement; no proof payloads, secrets or raw rows saved.
    stats = {m:{k:{"n":len(v),"median":median(v),"min":min(v),"max":max(v)}
                for k,v in d.items() if include_timings or k.endswith("_bytes")}
             for m,d in proof_metrics.items()}
    return {"status":"development_only","confirmatory":False,
            "seed_clusters":seed_count,"ledgers":seed_count*4,"views":seed_count*12,
            "reference_states":dict(ref_counts),"overall":overall,
            "per_regime":per_regime,"clean_trusted":clean,
            "matched_pairs":pair_counts,"proxy_observations_checked":participation_totals,
            "proof_metrics":stats,
            "limitations":["paired joint-directional subset is post-selection, not randomized equal-coverage comparison",
                "all inputs signed with public synthetic fixture keys; no signature failures in primary fixture",
                "participation proxy uses registry observations only; not a user-inclusion proof or LPOR replication",
                "auditor sees signed rows and commitment blinders; public proof still relies on adapter",
                "common R1 support oracle labels provisional; no proof of empirical source truth"]}


if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seeds",type=int,default=64)
    p.add_argument("--timings",action="store_true")
    a=p.parse_args()
    print(json.dumps(run(a.seeds,a.timings),sort_keys=True,indent=2))
