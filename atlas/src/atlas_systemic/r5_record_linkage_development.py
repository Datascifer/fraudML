"""R5.12/13 deterministic synthetic linkage and falsification study."""
import json
from copy import deepcopy
from hashlib import sha256
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from atlas_bench.model import identifier
from atlas_evidence.signing import sign
from atlas_proofs.proof import prove_with_openings,verify_proof
from .cap_evidence import public_hex
from atlas_constraints.engine import require,FAVORABLE,ADVERSE
from .record_risk import (ROLES,ANCHOR,REVIEWER,DOMAIN,RECEIPT,make_policy,
    fixture_rows,issue,row_ids,produce,verify_authorized,aggregate,rational)
from .clearing import clear
from .r5_identification_development import GRAPHS
from .clearing import exhaustive

def fixtures(graph="separate",threshold=0):
    ks={r:Ed25519PrivateKey.from_private_bytes(sha256(("ATLAS PUBLIC R5.12 TEST "+r).encode()).digest())
        for r in (*ROLES,ANCHOR,REVIEWER)}
    p=make_policy([identifier("r5-record",i) for i in range(2)],100,102,threshold,
                  deepcopy(GRAPHS[graph]),1,{r:public_hex(k) for r,k in ks.items()})
    rows=fixture_rows([[0,4],[4,0]],[5,5],[5,5])
    return p,ks,rows

def bundle_for(p,ks,rows,anchor=None,overrides=None):
    overrides=overrides or {}
    b={r:issue(p,r,overrides.get(r,rows),ks[r]) for r in ROLES}
    b[ANCHOR]=issue(p,ANCHOR,row_ids(rows,len(p["scope"]["entities"])) if anchor is None else anchor,ks[ANCHOR])
    return b

def run():
    p,ks,rows=fixtures();b=bundle_for(p,ks,rows);key=ks[REVIEWER]
    a=produce(p,b,key)
    assert verify_authorized(p,b,a)
    # Each test distinguishes valid math/proof from authorized exact input linkage.
    checks={}
    def reject(name,p2=p,b2=b,a2=a):
        ok=verify_authorized(p2,b2,a2)
        require(not ok,"unexpected acceptance: "+name);checks[name]="rejected"
    for name in ("source_signature","missing_anchor","unknown_role","source_mutation","wrong_population","signed_expired","signed_duplicate_id","signed_negative","role_substitution"):
        bb=deepcopy(b)
        if name=="source_signature":bb["a1"]["signature"]="00"*64
        elif name=="missing_anchor":del bb[ANCHOR]
        elif name=="unknown_role":bb["alien"]=bb["a1"]
        elif name=="source_mutation":bb["a1"]["body"]["payload"][0][4]+=1
        elif name=="wrong_population":bb[ANCHOR]=issue(p,ANCHOR,row_ids(rows,2)[:-1],ks[ANCHOR])
        elif name=="role_substitution":bb["a1"]=bb["a2"]
        else:
            body=bb["a1"]["body"]
            if name=="signed_expired":body["expires"]=101
            elif name=="signed_duplicate_id":body["payload"].insert(0,deepcopy(body["payload"][0]))
            else:body["payload"][0][4]=-1
            bb["a1"]=sign(DOMAIN,body,ks["a1"])
        reject(name,b2=bb)
    for name in ("replayed_policy","replayed_epoch","different_threshold","changed_dependency_graph","wrong_reviewer"):
        pp=deepcopy(p)
        if name=="replayed_policy":pp["tick"]=103
        elif name=="replayed_epoch":pp["scope"]["epoch"]=101
        elif name=="different_threshold":pp["threshold"]=1
        elif name=="changed_dependency_graph":pp["graph"]=deepcopy(GRAPHS["shared"])
        else:pp["keys"][REVIEWER]="00"*32
        reject(name,p2=pp)
    for name in ("wrong_payment","false_loss","changed_direction","wrong_row_digest","noncanonical_rational"):
        aa=deepcopy(a);body=aa["receipt"]["body"]
        if name=="wrong_payment":body["payments"][0]=[0,1]
        elif name=="false_loss":body["loss"]=[1,1]
        elif name=="changed_direction":body["direction"]=ADVERSE
        elif name=="wrong_row_digest":body["rows"]="00"*32
        else:body["payments"][0]=[body["payments"][0][0]*2,2]
        aa["receipt"]=sign(RECEIPT,body,key)
        reject(name,a2=aa)
    aa=deepcopy(a);aa["proof"]["ranges"][0][0][1]="00"*32;reject("tampered_proof",a2=aa)
    aa=deepcopy(a);aa["openings"]["left_blind"]="00"*32;reject("tampered_opening",a2=aa)
    aa=deepcopy(a);aa["binding"]["input"]="00"*32;reject("tampered_binding",a2=aa)
    # A cryptographically valid comparison with fake aggregates is still unlinked.
    aa=deepcopy(a);aa["proof"],aa["openings"]=prove_with_openings(2,1,a["binding"],key)
    assert verify_proof(aa["proof"],a["binding"],p["keys"][REVIEWER])
    reject("valid_but_wrong_aggregate_proof",a2=aa)
    for graph in ("shared","anchor_shared","unknown"):
        pp,kk,rr=fixtures(graph)
        reject("declared_"+graph,p2=pp,b2=bundle_for(pp,kk,rr))
        try:produce(pp,bundle_for(pp,kk,rr),kk[REVIEWER])
        except ValueError:pass
        else:raise AssertionError("producer admitted "+graph)
    # A single local liar cannot force a false output against two agreeing
    # genuinely separate honest sources; in A-only agreement, refuse.
    corrupt=deepcopy(rows);corrupt[0][4]+=1
    bb=bundle_for(p,ks,rows,overrides={"a1":corrupt})
    good=produce(p,bb,key);assert verify_authorized(p,bb,good)
    bb=bundle_for(p,ks,rows,overrides={"a1":corrupt,"a2":corrupt})
    try:produce(p,bb,key)
    except ValueError:checks["A_only_false_agreement"]="rejected"
    else:raise AssertionError("A-only false agreement")
    # Negative control: misdeclared shared upstream colludes on a smaller
    # amount, preserving IDs. The authorized replay verifies the wrong world.
    true_rows=fixture_rows([[0,4],[4,0]],[10,5],[5,5])
    assert row_ids(true_rows,2)==row_ids(rows,2)
    w,o,x=aggregate(true_rows,2);truth=clear(w,o,x)["outside_shortfall"]
    assert clear(w,o,x)["payments"]==exhaustive(w,o,x)
    claim=a["receipt"]["body"]
    assert truth>0 and claim["loss"]==[0,1] and claim["direction"]==FAVORABLE
    # Fractional clearing boundary: 10/3 cents is adverse at 3 and favorable
    # at 4; apply identical exact ceil comparison and private audit.
    boundaries={}
    for t in (3,4):
        pp,kk,_=fixtures(threshold=t)
        rr=fixture_rows([[0,2],[1,0]],[4,1],[0,4])
        b2=bundle_for(pp,kk,rr);a2=produce(pp,b2,kk[REVIEWER])
        assert verify_authorized(pp,b2,a2)
        body=a2["receipt"]["body"]
        assert body["loss"]==[10,3] and body["direction"]==(ADVERSE if t==3 else FAVORABLE)
        boundaries[str(t)]=body["direction"]
    return {"fractional_loss_threshold_checks":boundaries,"development_only":True,"adversarial_rejections":checks,"rejection_count":len(checks),
      "honest_link_valid":True,"single_local_liar_honest_group_valid":True,
      "valid_public_wrong_aggregate_proof_rejected_by_authorized_link":True,
      "hidden_shared_fault_negative_control":{"declared_graph":"separate","row_ids_equal":True,
        "authorized_link_accepted":True,"reported_loss":claim["loss"],"true_modeled_loss":rational(truth)},
      "limitations":["authorized reader sees rows, payment witness and blinders","public proof covers integer ceil(loss) <= threshold comparison, not clearing",
        "honesty/completeness of source data and declared graph unproved","synthetic fixture keys; not production"]}
if __name__=="__main__":print(json.dumps(run(),sort_keys=True,indent=2))
