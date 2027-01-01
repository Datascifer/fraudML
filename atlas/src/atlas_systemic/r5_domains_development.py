"""Matched evidence completeness/common-source failure; exposed fixtures only."""
import json
from collections import Counter,defaultdict
from functools import lru_cache
from atlas_bench.generator import opening_and_journal
from .cap_evidence import expected_contexts
from .evidence_domains import keys,policy_for,issue,decide,METHODS,SIGNERS,ANCHOR
from .r5_multinode import panels,acquire,assignment,SHOCKS,actual,ThresholdMetrics,THRESHOLDS
from .r5_development import network
from .evidence_bounds import Interval,bounds,shocked
from .coupled_caps import feasible,InconsistentEvidence

SCENARIOS=("honest","A_omits","A_understates","A_outage","B_outage","B_omits",
           "hidden_shared_omission","hidden_shared_understatement",
           "hidden_shared_with_anchor_omission","anchor_outage")
PATTERNS=("all_trusted","one_missing","four_missing","four_corrupt")


def inventory(nodes):
    return sorted([[i,k,v] for i,n in enumerate(nodes)
                   for k,v in opening_and_journal(*n)["contract_caps_cents"].items()])


def perturb(rows,mode):
    if mode=="omit":
        removed={tuple(max((r for r in rows if r[0]==i),key=lambda r:(r[2],r[1]))[:2])
                 for i in range(4)}
        return [r[:] for r in rows if tuple(r[:2]) not in removed]
    if mode=="understate":return [[i,k,max(1,v//2)] for i,k,v in rows]
    return [r[:] for r in rows]


def statements(p,rows,scenario,ks):
    if scenario not in SCENARIOS:raise ValueError("unknown scenario")
    s={}
    for role in SIGNERS:
        a=role.startswith("a")
        if (a and scenario=="A_outage") or (not a and scenario=="B_outage"):continue
        omit=(a and scenario=="A_omits") or (not a and scenario=="B_omits") or scenario in (
            "hidden_shared_omission","hidden_shared_with_anchor_omission")
        under=(a and scenario=="A_understates") or scenario=="hidden_shared_understatement"
        s[role]=issue(p,role,perturb(rows,"omit" if omit else "understate" if under else "honest"),ks[role])
    if scenario!="anchor_outage":
        anchor=perturb(rows,"omit") if scenario=="hidden_shared_with_anchor_omission" else rows
        s[ANCHOR]=issue(p,ANCHOR,[r[:2] for r in anchor],ks[ANCHOR])
    return s


def loss(w,pairs,shock,decision,*,source_absence_fallback=True):
    """No quorum/anchor -> original uncapped if optional; mismatch/reject abstain."""
    x=[shocked(p[0],s) for p,s in zip(pairs,shock,strict=True)]
    o=[p[1] for p in pairs]
    if decision.status in ("no_quorum","anchor_missing") and source_absence_fallback:
        return bounds(w,x,o),"uncapped"
    if decision.caps is None:return None,decision.status
    try:f=feasible(o,decision.caps)
    except InconsistentEvidence:return None,"inconsistent"
    # Singleton caps share additive total, so projected feasible box is exact.
    assert sum(f.upper)<=decision.caps.total
    return bounds(w,x,[Interval(a,b) for a,b in zip(f.lower,f.upper)]),"capped"


def run(seed_count=64):
    gs=panels(seed_count);ks=keys();cache=acquire(seed_count)
    nets=[tuple(map(tuple,network(d))) for d in (False,True)];reports={}
    cached_loss=lru_cache(maxsize=4096)(loss)
    for panel,networks in gs.items():
        capstats=defaultdict(Counter); metrics=defaultdict(Counter)
        thresholds=defaultdict(ThresholdMetrics)
        for index,nodes in enumerate(networks):
            cached_loss.cache_clear()
            rows=inventory(nodes);p=policy_for(expected_contexts(nodes),ks)
            truth=[cache[s,t,"trusted"].truth for s,t in nodes]
            true_o=[t[1] for t in truth]
            truths={(k,s):actual(w,truth,v) for k,w in enumerate(nets) for s,v in SHOCKS.items()}
            for scenario in SCENARIOS:
                bundle=statements(p,rows,scenario,ks)
                for m in METHODS:
                    d=decide(p,bundle,m);c=capstats[scenario,m]
                    c["networks"]+=1;c[d.status]+=1
                    if d.caps is not None:
                        c["scope_exact"]+=tuple(r[:2] for r in d.inventory)==tuple(tuple(r[:2]) for r in rows)
                        c["amounts_exact"]+=d.inventory==tuple(map(tuple,rows))
                        c["cap_contains_truth"]+=d.caps.contains(true_o)
                    for pat in PATTERNS:
                        views=[cache[s,t,r] for (s,t),r in zip(nodes,assignment(pat,index%4))]
                        assert [v.truth for v in views]==truth
                        pairs=tuple(v.estimates["role_local"] for v in views)
                        for k,w in enumerate(nets):
                            for sn,sv in SHOCKS.items():
                                # Outputs depend only on scoped evidence, never on truth.
                                interval,status=cached_loss(w,pairs,sv,d)
                                true=truths[k,sn];cc=metrics[scenario,m,pat]
                                cc["views"]+=1;cc[status]+=1
                                if interval is None:cc["unavailable"]+=1
                                else:
                                    cc["finite"]+=interval.upper is not None
                                    cc["unbounded"]+=interval.upper is None
                                    cc["miss_truth"]+=not interval.contains(true)
                                thresholds[scenario,m,pat].add(interval,[true],THRESHOLDS[1])
        reports[panel]={"networks":len(networks),"base_views":len(networks)*len(PATTERNS)*6,
          "cap_results":{s:{m:dict(capstats[s,m]) for m in METHODS} for s in SCENARIOS},
          "loss_results":{s:{m:{p:{**dict(metrics[s,m,p]),"threshold":thresholds[s,m,p].summary()}
               for p in PATTERNS} for m in METHODS} for s in SCENARIOS}}
    return {"status":"reused_development_only","fresh_pilot":False,"confirmatory":False,
      "seed_clusters":seed_count,"patterns":list(PATTERNS),"scenarios":list(SCENARIOS),
      "panels":reports,"assumptions":["declared domains pinned, true dependency graph unobserved",
      "manifest scope IDs only, not amounts or completeness beyond anchor",
      "two matching domains conditional on at most one faulty domain",
      "identical signatures from shared source not independent replication",
      "panels overlap, no inference; source and anchor synthetic inventory; no private proof"]}


if __name__=="__main__":
    print(json.dumps(run(),sort_keys=True,separators=(",",":")))
