"""Exploratory cap-source/coupled-network study on exposed development seeds only."""
from collections import Counter, defaultdict
from copy import deepcopy
from functools import lru_cache
from statistics import median
import argparse
import json
from pathlib import Path

from atlas_bench.generator import opening_and_journal
from atlas_evidence.fixtures import keys_for_development
from .cap_evidence import development_key, public_hex, expected_contexts, policy_for, issue, resolve
from .coupled_caps import coupled_bounds, InconsistentEvidence
from .evidence_bounds import bounds, shocked
from .r5_development import network, decimal_cents
from .r5_multinode import (panels, acquire, PATTERNS, assignment, SHOCKS,
                           actual, ThresholdMetrics, THRESHOLDS)

CAP_MODES=("honest","signed_understated")
GRANULARITIES=("aggregate","pairs","individual")
MODES={"honest":(1,1),"signed_understated":(3,4)}
PROFILES=("role_aggregate_rectangle","role_aggregate_coupled","role_pairs_coupled",
          "role_individual_coupled","signed_pairs_coupled")


def summary(values):
    if not values:
        return None
    return {"n":len(values),"median_cents":decimal_cents(median(values)),
            "max_cents":decimal_cents(max(values))}


class Outcome:
    def __init__(self):
        self.c=Counter()
        self.width=[]
        self.gap=[]
        self.tightening=[]
        self.thresholds={t:ThresholdMetrics() for t in THRESHOLDS}

    def add(self, interval, true, status="baseline", detail=None, *, use_rectangle=False):
        self.c["views"]+=1
        self.c[status]+=1
        for t,m in self.thresholds.items():
            m.add(interval,[true],t)
        if interval is None:
            self.c["unavailable"]+=1
            return
        self.c["available"]+=1
        self.c["contains_truth"]+=interval.contains(true)
        self.c["miss_truth"]+=not interval.contains(true)
        self.c["upper_below_truth"]+=interval.upper is not None and interval.upper<true
        self.c["lower_above_truth"]+=interval.lower>true
        if interval.upper is None:
            self.c["unbounded"]+=1
        else:
            self.c["finite"]+=1
            self.width.append(interval.width)
        if detail is not None and not use_rectangle:
            self.gap.append(detail.optimization_gap)
            self.tightening.append(detail.rectangular.upper-detail.interval.upper)
            self.c["zero_gap"]+=detail.optimization_gap==0
            self.c["strictly_tighter_than_projected_rectangle"]+=detail.interval!=detail.rectangular

    def report(self):
        names=("views","baseline","admitted","absent","rejected","inconsistent",
               "unavailable","available","finite","unbounded","contains_truth","miss_truth",
               "upper_below_truth","lower_above_truth","zero_gap","strictly_tighter_than_projected_rectangle")
        return {**{k:self.c[k] for k in names},"finite_width":summary(self.width),
                "upper_witness_gap":summary(self.gap),
                "coupling_tightening":summary(self.tightening),
                "thresholds":{str(t):m.summary() for t,m in self.thresholds.items()}}


def inputs(pairs, shocks):
    if any(p is None for p in pairs):
        raise ValueError("study uses role-local and signed-independent intervals only")
    return tuple(shocked(p[0],s) for p,s in zip(pairs,shocks,strict=True)),tuple(p[1] for p in pairs)


@lru_cache(maxsize=16384)
def calculate(w,x,o,caps):
    if caps is None:
        return bounds(w,x,o),None,"baseline"
    try:
        r=coupled_bounds(w,x,o,caps)
        return r.interval,r,"admitted"
    except InconsistentEvidence:
        return None,None,"inconsistent"


def cap_fixture(nodes, key, cap_inventory):
    """Model disclosed cap sums from separate complete origination inventory.

    Access benchmark contract ceilings only here. No balance is used to create
    a cap. The estimator receives only signed group statements and policy.
    """
    ceilings=[cap_inventory[n] for n in nodes]
    result={}
    for g in GRANULARITIES:
        policy=policy_for(expected_contexts(nodes),g,public_hex(key))
        states={}
        for mode in CAP_MODES:
            a,b=MODES[mode]
            statement=issue(policy,ceilings,key,numerator=a,denominator=b)
            status,caps=resolve(statement,policy)
            if status!="admitted":
                raise AssertionError("fixture cap authentication failed")
            states[mode]=caps
        bad=deepcopy(issue(policy,ceilings,key))
        bad["body"]["global_ceiling_cents"]+=1
        if resolve(bad,policy)!=("rejected",None) or resolve(None,policy)!=("absent",None):
            raise AssertionError("tampered/absent cap handling failed")
        result[g]=states
    return result


def run(seed_count=64):
    groups=panels(seed_count)
    key=development_key()
    assert public_hex(key) not in {public_hex(k) for k in keys_for_development().values()}
    # Build public auxiliary cap inventory before the evaluation cache; these
    # values are fixed contractual maxima, not closing balances or loss labels.
    cap_inventory={n:sum(opening_and_journal(*n)["contract_caps_cents"].values())
                   for n in sorted({n for networks in groups.values() for group in networks for n in group})}
    cache=acquire(seed_count)
    nets={name:tuple(tuple(row) for row in network(dense))
          for name,dense in (("ring",False),("dense",True))}
    result={}
    for panel,networks in groups.items():
        base=defaultdict(lambda:defaultdict(Outcome))
        capped=defaultdict(lambda:defaultdict(lambda:defaultdict(Outcome)))
        cap_fidelity=defaultdict(Counter)
        paired=defaultdict(Counter)
        truth_checks=0
        for index,nodes in enumerate(networks):
            calculate.cache_clear()
            caps=cap_fixture(nodes,key,cap_inventory)
            truths=[cache[s,t,"trusted"].truth for s,t in nodes]
            true_o=[t[1] for t in truths]
            # Cap semantic correctness evaluated using hidden truth, never admission.
            for g,states in caps.items():
                for m,c in states.items():
                    cap_fidelity[m]["certificates"]+=1
                    cap_fidelity[m]["contains_true_liabilities"]+=c.contains(true_o)
                    if m=="honest" and not c.contains(true_o):
                        raise AssertionError("honest complete inventory cap excludes true debt")
            true={(name,shock):actual(w,truths,svec) for name,w in nets.items()
                  for shock,svec in SHOCKS.items()}
            truth_checks+=len(true)
            for pattern in PATTERNS:
                regime=assignment(pattern,index%4)
                views=[cache[s,t,r] for (s,t),r in zip(nodes,regime)]
                if [v.truth for v in views]!=truths:
                    raise AssertionError("matched truth changed")
                for shock,svec in SHOCKS.items():
                    role=inputs([v.estimates["role_local"] for v in views],svec)
                    signed=inputs([v.estimates["independent_signed"] for v in views],svec)
                    for name,w in nets.items():
                        t=true[name,shock]
                        raw_role=calculate(w,*role,None)[0]
                        raw_signed=calculate(w,*signed,None)[0]
                        base[pattern]["role_uncapped"].add(raw_role,t)
                        base[pattern]["signed_uncapped"].add(raw_signed,t)
                        for mode in CAP_MODES:
                            a,ad,ast=calculate(w,*role,caps["aggregate"][mode])
                            p,pd,pst=calculate(w,*role,caps["pairs"][mode])
                            i,idetail,ist=calculate(w,*role,caps["individual"][mode])
                            s,sd,sst=calculate(w,*signed,caps["pairs"][mode])
                            rect=None if ad is None else ad.rectangular
                            outputs={"role_aggregate_rectangle":(rect,ad,ast,True),
                                     "role_aggregate_coupled":(a,ad,ast,False),
                                     "role_pairs_coupled":(p,pd,pst,False),
                                     "role_individual_coupled":(i,idetail,ist,False),
                                     "signed_pairs_coupled":(s,sd,sst,False)}
                            for method,(v,detail,status,is_rect) in outputs.items():
                                capped[mode][pattern][method].add(v,t,status,detail,use_rectangle=is_rect)
                                raw=raw_signed if method.startswith("signed") else raw_role
                                if v is not None and not raw.encloses(v):
                                    raise AssertionError("admitted cap expanded original box")
                            c=paired[mode,pattern]
                            c["views"]+=1
                            if a is not None:
                                c["aggregate_coupling_tighter"]+=a.upper<rect.upper
                                c["aggregate_new_finite"]+=raw_role.upper is None
                            # All group ceilings are additive from the same source.
                            # With consistent honest nested partition they must not widen.
                            if p is not None:
                                if a is None or not a.encloses(p):
                                    raise AssertionError("pair caps expanded aggregate bound")
                                c["pairs_tighter_than_aggregate"]+=p.upper<a.upper
                            if i is not None:
                                if p is None or not p.encloses(i):
                                    raise AssertionError("individual caps expanded pair bound")
                                c["individual_tighter_than_pairs"]+=i.upper<p.upper
        calculate.cache_clear()
        result[panel]={
            "networks":len(networks),"known_topology_views":truth_checks*len(PATTERNS),
            "unique_truth_checks":truth_checks,
            "cap_fidelity":{m:dict(c) for m,c in cap_fidelity.items()},
            "baseline":{p:{m:v.report() for m,v in d.items()} for p,d in base.items()},
            "cap_modes":{mode:{p:{m:v.report() for m,v in d.items()} for p,d in pats.items()}
                         for mode,pats in capped.items()},
            "paired":{mode:{p:dict(paired[mode,p]) for p in PATTERNS} for mode in CAP_MODES},
            "auth_negative_checks":{"tampered":len(networks)*len(GRANULARITIES),
                                    "absent":len(networks)*len(GRANULARITIES)},
        }
    return {"status":"reused_development_only","fresh_pilot":False,"confirmatory":False,
            "seed_clusters":seed_count,"thresholds_cents":list(THRESHOLDS),
            "cap_modes":{k:list(v) for k,v in MODES.items()},"panels":result,
            "limitations":["cap source derived from full synthetic opening contract inventory, not actual separate independently collected institution data",
                           "same reused overlapping panels as R5 multi-node; not independent observations",
                           "fixed nominal internal network, disjoint cap groups plus total, no general overlapping constraints",
                           "conditional outer bound and feasible witness gap, not certified global optimum unless gap zero",
                           "validly signed caps can be wrong, and honest cap cannot repair corrupt resource or existing liability intervals",
                           "scope includes all synthetic benchmark outside liabilities only; no assertion of legal limits or live completeness",
                           "public test key, no ZK, no secrecy or live authorization"]}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir",type=Path)
    args=parser.parse_args()
    result=run()
    if args.output_dir is None:
        print(json.dumps(result,sort_keys=True,indent=2))
        return
    args.output_dir.mkdir(parents=True,exist_ok=True)
    panels_result=result.pop("panels")
    result["panel_files"]={p:f"R5_CAPS_{p.upper()}.json" for p in panels_result}
    (args.output_dir/"R5_CAPS_METADATA.json").write_text(
        json.dumps(result,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    for p,data in panels_result.items():
        # Split cap-mode artifacts to keep each Git blob manageable.
        modes=data.pop("cap_modes")
        data["cap_mode_files"]={m:f"R5_CAPS_{p.upper()}_{m.upper()}.json" for m in modes}
        for m,d in modes.items():
            (args.output_dir/data["cap_mode_files"][m]).write_text(
                "{\n"+",\n".join("  "+json.dumps(k)+": "+json.dumps(d[k],sort_keys=True,separators=(",",":"))
                                   for k in sorted(d))+"\n}\n",encoding="utf-8")
        (args.output_dir/result["panel_files"][p]).write_text(
            "{\n"+",\n".join("  "+json.dumps(k)+": "+json.dumps(data[k],sort_keys=True,separators=(",",":"))
                               for k in sorted(data))+"\n}\n",encoding="utf-8")


if __name__=="__main__":
    main()
