"""Synthetic inventory corroboration with pinned failure-domain declarations.
Scope anchor attests IDs only; completeness is conditional on its truth.
No privacy protocol, independently verified dependency graph, or authorization.
"""
import hashlib
from collections import defaultdict
from dataclasses import dataclass
from atlas_bench.model import canonical,digest,MAX_CENTS
from atlas_constraints.engine import fields,integer,require,validate_context
from atlas_evidence.signing import sign,verify,hex_bytes
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from .cap_evidence import public_hex
from .coupled_caps import GroupCap,LiabilityCaps

PROFILE="atlas-r5-inventory-domain-v1"
SIGNERS=("a1","a2","b1")
ANCHOR="population"
METHODS=("signer_quorum","domain_quorum","anchored_signers","anchored_domains")


def keys():
    return {s:Ed25519PrivateKey.from_private_bytes(hashlib.sha256(
        canonical(["ATLAS PUBLIC TEST KEY",PROFILE,s])).digest()) for s in (*SIGNERS,ANCHOR)}


def policy_for(contexts,role_keys):
    p={"profile":PROFILE,"scope":{"contexts":contexts,"claim":"all_benchmark_outside_contract_limits"},
       "tick":102,"max_age":5,"roles":{s:{"key":public_hex(role_keys[s]),
        "domain":("A" if s.startswith("a") else "B" if s=="b1" else "P")}
        for s in (*SIGNERS,ANCHOR)}}
    validate_policy(p)
    return p


def validate_policy(p):
    fields(p,{"profile","scope","tick","max_age","roles"})
    require(p["profile"]==PROFILE,"wrong profile")
    fields(p["scope"],{"contexts","claim"})
    require(p["scope"]["claim"]=="all_benchmark_outside_contract_limits","wrong claim")
    cs=p["scope"]["contexts"]
    require(type(cs) is list and len(cs)==4,"four contexts")
    for c in cs:validate_context(c,c)
    require(len({c["entity_id"] for c in cs})==4,"duplicate member")
    epoch=cs[0]["epoch"]
    require(all(c["epoch"]==epoch for c in cs),"mixed epochs")
    integer(p["tick"],epoch,epoch+integer(p["max_age"],1,3650))
    fields(p["roles"],set((*SIGNERS,ANCHOR)))
    for a in p["roles"].values():
        fields(a,{"key","domain"})
        hex_bytes(a["key"],32)
        require(type(a["domain"]) is str and bool(a["domain"]),"missing domain")
    require(len({a["key"] for a in p["roles"].values()})==4,"duplicate public key")
    require(p["roles"][ANCHOR]["domain"] not in {p["roles"][s]["domain"] for s in SIGNERS},
            "anchor must have separate declared domain")
    return epoch


def rows_validate(rows,anchor=False):
    require(type(rows) is list and 1<=len(rows)<=4096,"bounded nonempty inventory")
    ids=[]
    for r in rows:
        require(type(r) is list and len(r)==(2 if anchor else 3),"row shape")
        integer(r[0],0,3);hex_bytes(r[1],16)
        if not anchor:integer(r[2],1,MAX_CENTS)
        ids.append(tuple(r[:2]))
    require(ids==sorted(set(ids)),"canonical unique rows")
    require({i for i,_ in ids}==set(range(4)),"every node represented")
    return tuple(ids)


def issue(p,role,rows,key):
    epoch=validate_policy(p)
    require(role in p["roles"],"unknown role")
    rows_validate(rows,role==ANCHOR)
    return sign(PROFILE,{"role":role,"domain":p["roles"][role]["domain"],
       "policy":digest(p),"scope":digest(p["scope"]),"issued":epoch,
       "expires":epoch+p["max_age"],"rows":rows},key)


def admit(p,role,statement):
    epoch=validate_policy(p)
    b=verify(PROFILE,statement,p["roles"][role]["key"])
    fields(b,{"role","domain","policy","scope","issued","expires","rows"})
    require(b["role"]==role and b["domain"]==p["roles"][role]["domain"]
      and b["policy"]==digest(p) and b["scope"]==digest(p["scope"]),"binding mismatch")
    issued=integer(b["issued"],epoch,p["tick"])
    integer(b["expires"],max(issued,p["tick"]),epoch+p["max_age"])
    rows_validate(b["rows"],role==ANCHOR)
    return b["rows"]


@dataclass(frozen=True)
class Decision:
    status:str
    caps:LiabilityCaps|None
    inventory:tuple|None
    signers:int=0
    domains:int=0


def decide(p,statements,method):
    """Exact agreement, not probabilistic independence. Fail closed on bad input.

    Missing witnesses are distinct from invalid signatures. A signed manifest
    can establish equality to its declared ID population, not global completeness.
    """
    validate_policy(p)
    require(method in METHODS and type(statements) is dict and
            set(statements)<=set(p["roles"]),"unsupported method/role")
    valid={}
    for role,statement in statements.items():
        if statement is None:continue
        try:valid[role]=admit(p,role,statement)
        except (ValueError,TypeError,KeyError,OverflowError):
            return Decision("rejected",None,None)
    anchored=method.startswith("anchored")
    by_domain=method.endswith("domains") or method=="domain_quorum"
    if anchored and ANCHOR not in valid:return Decision("anchor_missing",None,None)
    candidates=defaultdict(list)
    for s in SIGNERS:
        if s in valid:candidates[tuple(map(tuple,valid[s]))].append(s)
    eligible=[]
    for rows,ss in candidates.items():
        ds={p["roles"][s]["domain"] for s in ss}
        if (len(ds) if by_domain else len(ss))>=2:
            eligible.append((rows,ss,ds))
    if len(eligible)!=1:return Decision("no_quorum" if not eligible else "conflict",None,None)
    rows,ss,ds=eligible[0]
    if anchored and tuple(r[:2] for r in rows)!=tuple(map(tuple,valid[ANCHOR])):
        return Decision("population_mismatch",None,None,len(ss),len(ds))
    totals=[sum(r[2] for r in rows if r[0]==i) for i in range(4)]
    caps=LiabilityCaps(sum(totals),tuple(GroupCap((i,),v) for i,v in enumerate(totals)))
    return Decision("admitted",caps,rows,len(ss),len(ds))
