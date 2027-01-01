"""R5.7–8 finite topology uncertainty and bounded optimization diagnostics."""
from collections import Counter
from statistics import median
import json
from .topology_grid import lattice,candidate_set
from .refine_caps import refine
from .r5_multinode import panels,acquire,assignment,actual,SHOCKS
from .r5_development import network,decimal_cents
from .r5_domains_development import inventory,statements
from .evidence_domains import keys,policy_for,decide
from .cap_evidence import expected_contexts
from .coupled_caps import LiabilityCaps,GroupCap
from .evidence_bounds import Interval,envelope,shocked,bounds


def stats(v):
    return {"n":len(v),"median_cents":decimal_cents(median(v)),"max_cents":decimal_cents(max(v))} if v else None


def run(seed_count=16,budget=8):
    # Deliberately prespecified prefix of already exposed development clusters.
    if seed_count not in (4,8,16):raise ValueError("exposed prefix 4,8,16")
    gs=panels(seed_count);cache=acquire(seed_count);ks=keys()
    prior=[tuple(map(tuple,network(d))) for d in (False,True)]
    nets=candidate_set(2);reports={}
    for panel,groups in gs.items():
        c=Counter();expanded=[];prior_width=[];full_width=[];evidence_width=[]
        gaps_before=[];gaps_after=[];tightening=[]
        for idx,nodes in enumerate(groups):
            truth=[cache[s,t,"trusted"].truth for s,t in nodes]
            rows=inventory(nodes)
            policy=policy_for(expected_contexts(nodes),ks)
            d=decide(policy,statements(policy,rows,"honest",ks),"anchored_domains")
            assert d.status=="admitted"
            o_hi=[g.ceiling for g in d.caps.groups]
            total=sum(o_hi)
            aggregate=LiabilityCaps(total,(GroupCap((0,1,2,3),total),))
            for sn,sv in SHOCKS.items():
                vals={w:actual(w,truth,sv) for w in nets}
                old=Interval(min(vals[w] for w in prior),max(vals[w] for w in prior))
                full=Interval(min(vals.values()),max(vals.values()))
                c["topology_shock_groups"]+=1
                c["true_topology_evaluations"]+=len(vals)
                c["two_topology_excludes_candidate"]+=not old.encloses(full)
                c["candidate_losses_excluded"]+=sum(not old.contains(v) for v in vals.values())
                prior_width.append(old.width);full_width.append(full.width)
                expanded.append(full.width-old.width)
                for pat in ("all_trusted","four_missing"):
                    views=[cache[s,t,r] for (s,t),r in zip(nodes,assignment(pat,idx%4))]
                    x=[shocked(v.estimates["role_local"][0],s) for v,s in zip(views,sv)]
                    o=[v.estimates["role_local"][1] for v in views]
                    assert all(v.truth==t for v,t in zip(views,truth))
                    capped=[Interval(a.lower,min(a.upper,h) if a.upper is not None else h)
                            for a,h in zip(o,o_hi)]
                    pred=envelope([bounds(w,x,capped) for w in nets])
                    c["evidence_envelopes"]+=1
                    c["evidence_envelopes_contain_all"]+=all(pred.contains(v) for v in vals.values())
                    evidence_width.append(pred.width)
                    # Fixed topology refinement: aggregate cap, not singleton cap.
                    # Limit initial prefix to eight mixed/two clean groups for compute.
                    if idx >= (8 if panel=="mixed_strata" else 2):continue
                    for w in prior:
                        rr=refine(w,x,o,aggregate,budget)
                        c["refinement_views"]+=1
                        c["refined_contains_truth"]+=rr.interval.contains(vals[w])
                        c["upper_tightened"]+=rr.interval.upper<rr.initial_upper
                        c["witness_improved"]+=rr.witness>rr.initial_witness
                        c["root_gap_zero"]+=rr.initial_upper==rr.initial_witness
                        c["final_gap_zero"]+=rr.gap==0
                        c["box_evaluations"]+=rr.box_evaluations
                        gaps_before.append(rr.initial_upper-rr.initial_witness)
                        gaps_after.append(rr.gap)
                        tightening.append(rr.initial_upper-rr.interval.upper)
        reports[panel]={"networks":len(groups),"counts":dict(c),
           "two_topology_width":stats(prior_width),"lattice_plus_dense_width":stats(full_width),
           "width_increase":stats(expanded),"honest_cap_evidence_envelope_width":stats(evidence_width),
           "root_gap":stats(gaps_before),"refined_gap":stats(gaps_after),"upper_tightening":stats(tightening)}
    return {"status":"reused_development_only","seed_prefix":seed_count,"grid":2,
      "lattice_matrices":len(lattice(2)),"candidate_topologies":len(nets),
      "budget_splits":budget,"panels":reports,"confirmatory":False,"fresh_pilot":False,
      "limitations":["exact finite equal-margin lattice plus dense, not full continuous topology set or real reconstruction",
      "conditional honest cap and role-local input, no private proof","bounded continuous liability refinement; gap may remain",
      "overlapping panels, fixed prefix, no inference or new data"]}


if __name__=="__main__":print(json.dumps(run(),sort_keys=True,indent=2))
