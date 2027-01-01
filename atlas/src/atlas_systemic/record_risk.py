"""R5.12 authorized-reader record -> exact clearing -> threshold proof linkage.

Synthetic, bounded single currency/period. Public aggregate proof alone does
NOT verify records, lineage, scope or clearing. Private audit needs rows and
blinders. Fixture policies are passed out of band, never inferred from bundle.
"""
from collections import defaultdict
from fractions import Fraction as F
from math import ceil
from atlas_bench.model import canonical,digest,identifier,MAX_CENTS
from atlas_constraints.engine import fields,require,integer,MAX_TOTAL,FAVORABLE,ADVERSE
from atlas_evidence.signing import sign,verify,hex_bytes
from atlas_proofs.proof import prove_with_openings,verify_proof,ph,sh
from atlas_proofs.group import commit
from .clearing import clear
from .provenance_graph import Graph

PROFILE="atlas-r5-record-risk-v1"
ROLES=("a1","a2","b1")
ANCHOR="anchor"
REVIEWER="reviewer"
DOMAIN=PROFILE+"-record"
RECEIPT=PROFILE+"-receipt"

def make_policy(entities,epoch,tick,threshold,graph,budget,keys):
    p={"profile":PROFILE,"scope":{"entities":entities,"epoch":epoch,
       "currency":"USD","unit":"cent","model":"restricted-one-period-en-v1"},
       "tick":tick,"threshold":threshold,"graph":graph,"failure_budget":budget,"keys":keys}
    policy_validate(p)
    return p

def policy_validate(p):
    fields(p,{"profile","scope","tick","threshold","graph","failure_budget","keys"})
    require(p["profile"]==PROFILE,"profile")
    s=p["scope"];fields(s,{"entities","epoch","currency","unit","model"})
    require(s["currency"]=="USD" and s["unit"]=="cent" and s["model"]=="restricted-one-period-en-v1","model/scope")
    entities=s["entities"]
    require(type(entities) is list and 2<=len(entities)<=8,"entity count")
    for e in entities:hex_bytes(e,16)
    require(len(set(entities))==len(entities),"duplicate entities")
    epoch=integer(s["epoch"],0,10**9-10)
    integer(p["tick"],epoch,epoch+5);integer(p["threshold"],0,MAX_TOTAL)
    integer(p["failure_budget"],0,2)
    fields(p["keys"],set((*ROLES,ANCHOR,REVIEWER)))
    for k in p["keys"].values():hex_bytes(k,32)
    require(len(set(p["keys"].values()))==len(p["keys"]),"duplicate authority key")
    g=Graph.from_mapping(p["graph"])
    require(set((*ROLES,ANCHOR))<=set(p["graph"]),"missing graph roles")
    return len(entities),g

def row_ids(rows,n):
    require(type(rows) is list and 1<=len(rows)<=4096,"row count")
    ids=[]
    for row in rows:
        require(type(row) is list and len(row)==5,"row shape")
        rid,kind,origin,destination,amt=row
        hex_bytes(rid,16);integer(origin,0,n-1)
        require(kind in ("resource","outside","internal"),"record kind")
        require(type(destination) is int,"destination integer")
        if kind=="internal":
            integer(destination,0,n-1);require(destination!=origin,"internal self debt")
        else:require(destination==-1,"external destination")
        integer(amt,1,MAX_CENTS)
        ids.append(rid)
    require(ids==sorted(set(ids)),"canonical unique rows")
    return ids

def aggregate(rows,n):
    row_ids(rows,n)
    w=[[0]*n for _ in range(n)];x=[0]*n;o=[0]*n
    for _,kind,i,j,amt in rows:
        if kind=="resource":x[i]+=amt
        elif kind=="outside":o[i]+=amt
        else:w[i][j]+=amt
    require(all(a>0 for a in o),"positive outside obligations required")
    require(sum(x)<=MAX_TOTAL and sum(o)+sum(map(sum,w))<=MAX_TOTAL,"aggregate limit")
    return w,o,x

def issue(p,role,payload,key):
    n,_=policy_validate(p);require(role in (*ROLES,ANCHOR),"source role")
    if role==ANCHOR:
        validate_ids(payload)
    else:row_ids(payload,n)
    body={"role":role,"policy":digest(p),"scope":digest(p["scope"]),
          "issued":p["scope"]["epoch"],"expires":p["scope"]["epoch"]+5,"payload":payload}
    return sign(DOMAIN,body,key)

def validate_ids(ids):
    require(type(ids) is list and 1<=len(ids)<=4096,"anchor IDs")
    for i in ids:hex_bytes(i,16)
    require(ids==sorted(set(ids)),"canonical anchor IDs")

def authenticate(p,role,statement,n):
    b=verify(DOMAIN,statement,p["keys"][role])
    fields(b,{"role","policy","scope","issued","expires","payload"})
    require(b["role"]==role and b["policy"]==digest(p) and b["scope"]==digest(p["scope"]),"binding")
    epoch=p["scope"]["epoch"]
    issued=integer(b["issued"],epoch,p["tick"])
    integer(b["expires"],max(issued,p["tick"]),epoch+5)
    if role==ANCHOR:validate_ids(b["payload"])
    else:row_ids(b["payload"],n)
    return b["payload"]

def select(p,bundle):
    n,g=policy_validate(p)
    require(type(bundle) is dict and set(bundle)<=set((*ROLES,ANCHOR)),"bundle roles")
    # Missing optional amount signer allowed; malformed supplied source fails closed.
    valid={r:authenticate(p,r,v,n) for r,v in bundle.items()}
    require(ANCHOR in valid,"missing population witness")
    require(g.ancestors(ANCHOR) is not None,"unknown anchor lineage")
    groups=defaultdict(list)
    for r in ROLES:
        if r in valid:groups[canonical(valid[r])].append(r)
    chosen=[roles for roles in groups.values() if len(roles)>=2 and g.robust(roles,p["failure_budget"])]
    require(len(chosen)==1,"no unique robust agreeing amount group")
    roles=chosen[0];rows=valid[roles[0]]
    require(row_ids(rows,n)==valid[ANCHOR],"population mismatch")
    return rows,tuple(roles),aggregate(rows,n)

def rational(v):
    q=F(v);return [q.numerator,q.denominator]

def parse_rational(v):
    require(type(v) is list and len(v)==2 and all(type(k) is int and 0<=k.bit_length()<=2048 for k in v),"rational encoding")
    require(v[0]>=0 and v[1]>0,"rational range")
    q=F(*v);require(rational(q)==v,"noncanonical rational")
    return q

def check_witness(w,o,x,encoded):
    """Re-evaluate fixed-point equations without calling producer's solver."""
    n=len(w);require(type(encoded) is list and len(encoded)==n,"payment vector")
    q=[parse_rational(v) for v in encoded]
    debt=[sum(row)+o[i] for i,row in enumerate(w)]
    require(all(d>0 for d in debt),"positive debts")
    for i in range(n):
        available=F(x[i])+sum(F(w[j][i],debt[j])*q[j] for j in range(n))
        require(q[i]==min(F(debt[i]),available),"clearing fixed point")
    return sum(o)-sum(F(o[i],debt[i])*q[i] for i in range(n))

def make_binding(p,bundle,receipt,direction):
    return {"scope":digest(p["scope"]),"policy":digest(p),
            "input":digest({"source_bundle":digest(bundle),"signed_receipt":digest(receipt)}),
            "mode":"outside_shortfall","predicate":"outside_shortfall","direction":direction}

def receipt_body(p,bundle,rows,roles,payments,loss):
    direction=FAVORABLE if loss<=p["threshold"] else ADVERSE
    return {"profile":PROFILE,"policy":digest(p),"scope":digest(p["scope"]),
            "source_bundle":digest(bundle),"rows":digest(rows),"endorsers":list(roles),
            "payments":payments,"loss":rational(loss),"threshold":p["threshold"],"direction":direction,
            "classification":"conditional_research_only"}

def produce(p,bundle,key):
    rows,roles,(w,o,x)=select(p,bundle)
    r=clear(w,o,x);payments=[rational(v) for v in r["payments"]];loss=r["outside_shortfall"]
    require(check_witness(w,o,x,payments)==loss,"producer witness")
    body=receipt_body(p,bundle,rows,roles,payments,loss)
    receipt=sign(RECEIPT,body,key)
    binding=make_binding(p,bundle,receipt,body["direction"])
    proof,openings=prove_with_openings(p["threshold"],ceil(loss),binding,key)
    return {"receipt":receipt,"binding":binding,"proof":proof,"openings":openings}

def verify_authorized(p,bundle,artifact):
    """Fail closed on policy, source, clearing, receipt, proof or opening change."""
    try:
        fields(artifact,{"receipt","binding","proof","openings"})
        rows,roles,(w,o,x)=select(p,bundle)
        body=verify(RECEIPT,artifact["receipt"],p["keys"][REVIEWER])
        loss=check_witness(w,o,x,body["payments"])
        expected=receipt_body(p,bundle,rows,roles,body["payments"],loss)
        require(canonical(body)==canonical(expected),"receipt mismatch")
        binding=make_binding(p,bundle,artifact["receipt"],expected["direction"])
        require(canonical(artifact["binding"])==canonical(binding),"proof binding")
        require(verify_proof(artifact["proof"],binding,p["keys"][REVIEWER]),"proof invalid")
        openings=artifact["openings"];fields(openings,{"left_blind","right_blind"})
        proof_body=artifact["proof"]["statement"]["body"]
        require(ph(proof_body["left"])==commit(p["threshold"],sh(openings["left_blind"])) and
                ph(proof_body["right"])==commit(ceil(loss),sh(openings["right_blind"])),"aggregate opening mismatch")
        return True
    except (ValueError,TypeError,KeyError,OverflowError,IndexError):return False

def fixture_rows(w,o,x):
    """Explicit synthetic exact-value rows, no bank source or actual valuation."""
    rows=[]
    for i,(outside,resource) in enumerate(zip(o,x,strict=True)):
        for kind,j,amount in [("outside",-1,outside),("resource",-1,resource),
                              *(("internal",j,v) for j,v in enumerate(w[i]))]:
            if amount:rows.append([identifier("r5-record-risk-fixture",kind,i,j),kind,i,j,amount])
    return sorted(rows)
