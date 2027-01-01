"""Finite constructive R5.10/11 diagnostics, no new sampled seed or prevalence."""
import json
from itertools import product,combinations
from .identifiability import identify
from .provenance_graph import Graph
from .clearing import clear,exhaustive
from atlas_bench.model import digest
from atlas_evidence.signing import sign,verify
from .evidence_domains import keys
from .cap_evidence import public_hex

ROLES=("a1","a2","b1")
GRAPHS={
 "separate":{"a1":["A"],"a2":["A"],"b1":["B"],"A":[],"B":[],"P":[],"anchor":["P"]},
 "shared":{"a1":["A"],"a2":["A"],"b1":["B"],"A":["common"],"B":["common"],"common":[],"P":[],"anchor":["P"]},
 "anchor_shared":{"a1":["A"],"a2":["A"],"b1":["B"],"A":["common"],"B":["common"],"common":[],"P":["common"],"anchor":["P"]},
 "multi_parent":{"a1":["A","cloud"],"a2":["A"],"b1":["B","cloud"],"A":[],"B":[],"cloud":[],"P":[],"anchor":["P"]},
 "unknown":{"a1":["A"],"a2":["A"],"b1":None,"A":[],"P":[],"anchor":["P"]},
}

def run():
    count=0;labels={};checks=0
    for a,b in product(range(3),repeat=2):
        w=[[0,a],[b,0]]
        for x in product(range(4),repeat=2):
            for lo in product(range(1,4),repeat=2):
                for cap in (list(lo),[lo[0]+2,lo[1]+2],[None,lo[1]+2]):
                    for t in (0,2,5):
                        r=identify(w,x,lo,cap,t);count+=1
                        labels[r.classification]=labels.get(r.classification,0)+1
                        if all(c is not None for c in cap):
                            ys=[clear(w,o,x)["outside_shortfall"] for o in product(*(range(l,c+1) for l,c in zip(lo,cap)))]
                            assert r.loss.lower==min(ys) and r.loss.upper==max(ys)
                            checks+=len(ys)
                        else:
                            assert r.loss.upper is None
                        if r.opposing_world is not None:
                            assert clear(w,r.low_world,x)["outside_shortfall"]<=t
                            assert clear(w,r.opposing_world,x)["outside_shortfall"]>t
                            assert clear(w,r.opposing_world,x)["payments"]==exhaustive(w,r.opposing_world,x)
    reports={}
    for name,edges in GRAPHS.items():
        g=Graph.from_mapping(edges);pairs={}
        for roles in [*combinations(ROLES,2),ROLES,(*ROLES,"anchor")]:
            m=g.minimum_cover(roles)
            d={"minimum_cover":m,"robust_to_one_modeled_failure":g.robust(roles,1)}
            if m is not None:
                bad=[node for node in edges if set(g.affected([node],roles))==set(roles)]
                assert bool(bad)==(len(m)==1)
                d["single_failure_causes"]=sorted(bad)
            pairs["+".join(roles)]=d
        reports[name]=pairs
    # Explicit deterministic signed-observation collision, not a hash collision:
    # the observation map deliberately omits unobserved outside liabilities.
    w=[[0,4],[4,0]];x=[5,5];declared=[5,5]
    ks=keys()
    def transcript(world):
        assert all(a<=b for a,b in zip(declared,world))
        body={"w":w,"resources":x,"disclosed_outside":declared,"epoch":100}
        ss=[sign("atlas-identification-example",body,ks[r]) for r in ROLES]
        assert all(verify("atlas-identification-example",s,public_hex(ks[r]))==body for r,s in zip(ROLES,ss))
        return ss
    worlds=([5,5],[10,5])
    messages=[transcript(o) for o in worlds]
    assert messages[0]==messages[1]
    collision={"observation_digest":digest(messages[0]),"worlds":worlds,
               "losses_cents":[str(clear(w,o,x)["outside_shortfall"]) for o in worlds],
               "all_signatures_valid":True,"transcripts_identical":True}
    return {"signed_observation_collision":collision,"development_only":True,"finite_threshold_cases":count,"finite_world_evaluations":checks,
            "classification_counts":labels,"graphs":reports,
            "scope":"exhaustive small illustrative scenarios, declared graph only, no new pilot"}
if __name__=="__main__":print(json.dumps(run(),sort_keys=True,indent=2))
