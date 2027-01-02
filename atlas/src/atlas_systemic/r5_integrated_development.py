"""R5.9 matched developmental comparison; no private clearing claim."""
from collections import Counter,defaultdict
from functools import lru_cache
from statistics import median
import json
from atlas_bench.generator import make_pair
from atlas_bench.model import STRATA
from atlas_evidence.fixtures import keys_for_development,sign_public
from atlas_assurance.comparators import evaluated
from atlas_assurance.reference import reference
from atlas_constraints.engine import INSUFFICIENT
from .evidence_domains import keys,policy_for,decide
from .cap_evidence import expected_contexts
from .r5_domains_development import inventory,statements,loss,PATTERNS
from .r5_multinode import panels,acquire,assignment,actual,estimate,SHOCKS,THRESHOLDS,ThresholdMetrics
from .r5_development import network,decimal_cents
from .topology_grid import candidate_set
from .coupled_caps import LiabilityCaps,GroupCap,coupled_bounds,InconsistentEvidence
from .refine_caps import refine
from .evidence_bounds import envelope,shocked

SCENARIOS=("honest","A_omits","B_outage","hidden_shared_omission",
           "hidden_shared_understatement","hidden_shared_with_anchor_omission")
METHODS=("signed_two","role_two","role_grid","signer_grid","domain_grid",
         "anchored_two","anchored_grid","aggregate_two","refined_aggregate_two")

def aggregate(w,pairs,shock,d,budget):
    if d.caps is None:return loss(w,pairs,shock,d)
    caps=LiabilityCaps(d.caps.total,(GroupCap((0,1,2,3),d.caps.total),))
    x=[shocked(p[0],s) for p,s in zip(pairs,shock,strict=True)]
    o=[p[1] for p in pairs]
    try:
        value=(refine(w,x,o,caps,budget).interval if budget else coupled_bounds(w,x,o,caps).interval)
    except InconsistentEvidence:return None,"inconsistent"
    return value,"capped"

def compose(vals):
    statuses={s for _,s in vals}
    if len(statuses)!=1:raise AssertionError("topology-dependent admission")
    status=statuses.pop()
    if any(v is None for v,_ in vals):
        if not all(v is None for v,_ in vals):raise AssertionError("partial unavailable set")
        return None,status
    return envelope([v for v,_ in vals]),status

def proof_diagnostic(seed_count):
    """Same node cases, prior R2 aggregate proof endpoint only; not network proof."""
    ks=keys_for_development();metrics=defaultdict(Counter)
    for seed in range(seed_count):
        for st in STRATA:
            for pub,oracle in make_pair(seed,st):
                ss,p=sign_public(pub,ks)
                outs,_,_=evaluated(pub,ss,p,ks)
                ref=reference(pub,oracle)
                for suffix in ("issuer","reconciled"):
                    c=metrics[oracle["regime"],suffix];c["node_views"]+=1
                    signed=outs["signed_"+suffix];proof=outs["proof_"+suffix]
                    linked=outs["audited_proof_"+suffix]
                    c["signed_directional"]+=signed!=INSUFFICIENT
                    c["verified_directional"]+=proof!=INSUFFICIENT
                    c["audited_directional"]+=linked!=INSUFFICIENT
                    c["verified_false_favorable"]+=proof=="FAVORABLE" and ref.economic_truth=="ADVERSE"
                    if signed!=proof or proof!=linked:raise AssertionError("proof linkage mismatch")
    return {r:{s:dict(c) for (rr,s),c in metrics.items() if rr==r}
            for r in sorted({r for r,_ in metrics})}

def run(seed_count=8,budget=2):
    if seed_count not in (4,8):raise ValueError("exposed prefix 4 or 8")
    cache=acquire(seed_count);ks=keys();prior=tuple(tuple(map(tuple,network(d))) for d in (False,True))
    nets=candidate_set(2);reports={}
    for panel,groups in panels(seed_count).items():
        counts=defaultdict(Counter);threshold=defaultdict(ThresholdMetrics);widths=defaultdict(list)
        capped=lru_cache(maxsize=None)(loss)
        agg=lru_cache(maxsize=None)(aggregate)
        uncapped=lru_cache(maxsize=None)(lambda w,p,sv:estimate(w,p,sv))
        for idx,nodes in enumerate(groups):
            capped.cache_clear();agg.cache_clear();uncapped.cache_clear()
            p=policy_for(expected_contexts(nodes),ks);rows=inventory(nodes)
            decisions={}
            for scenario in SCENARIOS:
                bundle=statements(p,rows,scenario,ks)
                decisions[scenario]={m:decide(p,bundle,m) for m in ("signer_quorum","domain_quorum","anchored_domains")}
            # Truth only for post-output evaluation; never a predictor argument.
            truth=[cache[s,t,"trusted"].truth for s,t in nodes]
            for sn,sv in SHOCKS.items():
                truth_all=[actual(w,truth,sv) for w in nets]
                truth_two=[actual(w,truth,sv) for w in prior]
                for pat in PATTERNS:
                    views=[cache[s,t,r] for (s,t),r in zip(nodes,assignment(pat,idx%4))]
                    local=tuple(v.estimates["role_local"] for v in views)
                    signed=tuple(v.estimates["independent_signed"] for v in views)
                    base={name:compose([(uncapped(w,ps,sv),"uncapped") for w in ws])
                          for name,ps,ws in (("signed_two",signed,prior),("role_two",local,prior),
                                             ("role_grid",local,nets))}
                    for scenario in SCENARIOS:
                        ds=decisions[scenario]
                        out=dict(base)
                        for name,dm,ws in (("signer_grid","signer_quorum",nets),
                                           ("domain_grid","domain_quorum",nets),
                                           ("anchored_two","anchored_domains",prior),
                                           ("anchored_grid","anchored_domains",nets)):
                            out[name]=compose([capped(w,local,sv,ds[dm]) for w in ws])
                        for name,b in (("aggregate_two",0),("refined_aggregate_two",budget)):
                            out[name]=compose([agg(w,local,sv,ds["anchored_domains"],b) for w in prior])
                        raw,tight=out["aggregate_two"][0],out["refined_aggregate_two"][0]
                        if (raw is None)!=(tight is None) or (raw is not None and not raw.encloses(tight)):
                            raise AssertionError("refinement widened or changed admission")
                        # Common 43-topology truth reference for all methods;
                        # separately score native set to avoid attributing omissions to arithmetic.
                        for m,(val,status) in out.items():
                            k=(scenario,pat,m);c=counts[k];c["views"]+=1;c[status]+=1
                            if m=="refined_aggregate_two":
                                c["upper_tightened_vs_aggregate"]+=raw is not None and tight.upper!=raw.upper
                            if val is None:c["unavailable"]+=1
                            else:
                                c["finite"]+=val.upper is not None;c["unbounded"]+=val.upper is None
                                c["miss_any_candidate"]+=not all(val.contains(v) for v in truth_all)
                                native=truth_all if m.endswith("grid") else truth_two
                                c["miss_native"]+=not all(val.contains(v) for v in native)
                                if val.width is not None:widths[k].append(val.width)
                            threshold[k].add(val,truth_all,THRESHOLDS[1])
        reports[panel]={"networks":len(groups),"results":{s:{pat:{m:{
            **dict(counts[s,pat,m]),"threshold_all_candidates":threshold[s,pat,m].summary(),
            "median_finite_width_cents":decimal_cents(median(widths[s,pat,m])) if widths[s,pat,m] else None
            } for m in METHODS} for pat in PATTERNS} for s in SCENARIOS}}
    return {"status":"reused_development_only","fresh_pilot":False,"confirmatory":False,
            "seed_prefix":seed_count,"candidate_topologies":len(nets),"budget_splits":budget,
            "scenarios":list(SCENARIOS),"patterns":list(PATTERNS),"methods":list(METHODS),
            "panels":reports,"prior_aggregate_proof_diagnostic":proof_diagnostic(seed_count),
            "limitations":["two overlapping reused panels; no significance or independent review",
             "aggregate/refined paths use two topologies only and deliberately coarsened aggregate ceiling",
             "native and common finite topology scores distinct; no continuous topology coverage",
             "proof diagnostic is R2 reserve predicate on same node cases, not a proof linked to network clearing",
             "all inventory sources synthetic; declared lineage and scope not guaranteed true"]}

if __name__=="__main__":print(json.dumps(run(),sort_keys=True,separators=(",",":")))
