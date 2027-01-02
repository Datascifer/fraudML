"""Noninteractive OR bit-range proofs; limited to aggregate comparisons.

No raw-record valuation/aggregation circuit, no production security audit.
Each bit is committed with an independent blinding except final balancing
blinder; Schnorr OR demonstrates log_H(B) or log_H(B-2^i G).
"""
from atlas_bench.model import canonical, digest
from atlas_evidence.signing import hex_bytes, sign, verify
from atlas_constraints.engine import fields, require, MAX_TOTAL, FAVORABLE, ADVERSE
from . import VERSION
from .group import ORDER,ZERO,H,G,base,mul,add,sub,commit,random_scalar,hash_scalar,decode_scalar,scalar,point

BITS=64
WEIGHTS=[base(2**i) for i in range(BITS)]
LIMIT=2**BITS
DOMAIN="atlas-m5-aggregate-attestation-v1"

def hx(p):return p.hex()
def ph(s):return point(hex_bytes(s,32))
def sh(s):return decode_scalar(hex_bytes(s,32))
def ch(statement,part,i,b,t0,t1):
    return hash_scalar(canonical([VERSION,statement,part,i,hx(b),hx(t0),hx(t1)]))

def range_prove(value,blind,C,statement,part):
    require(type(value) is int and 0<=value<LIMIT and commit(value,blind)==C,"range witness")
    blinds=[random_scalar() for _ in range(BITS-1)]
    blinds.append((blind-sum(blinds))%ORDER)
    result=[]
    for i,r in enumerate(blinds):
        bit=(value>>i)&1
        b=add(WEIGHTS[i] if bit else ZERO,mul(r,H))
        Y=[b,sub(b,WEIGHTS[i])]
        fake=1-bit
        e=[0,0];z=[0,0];t=[None,None]
        e[fake]=random_scalar();z[fake]=random_scalar()
        t[fake]=sub(mul(z[fake],H),mul(e[fake],Y[fake]))
        k=random_scalar();t[bit]=mul(k,H)
        e[bit]=(ch(statement,part,i,b,t[0],t[1])-e[fake])%ORDER
        z[bit]=(k+e[bit]*r)%ORDER
        result.append([hx(b),*(scalar(v).hex() for v in e+z)])
    return result

def range_verify(C,statement,part,proof):
    require(type(proof) is list and len(proof)==BITS,"range size")
    total=ZERO
    for i,row in enumerate(proof):
        require(type(row) is list and len(row)==5,"bit proof schema")
        b=ph(row[0]);e0,e1,z0,z1=map(sh,row[1:])
        Y1=sub(b,WEIGHTS[i])
        t0=sub(mul(z0,H),mul(e0,b));t1=sub(mul(z1,H),mul(e1,Y1))
        require((e0+e1)%ORDER==ch(statement,part,i,b,t0,t1),"OR challenge mismatch")
        total=add(total,b)
    require(total==C,"bit commitments do not sum")

def _bind(binding):
    fields(binding,{"scope","policy","input","mode","predicate","direction"})
    for k in ("scope","policy","input"):hex_bytes(binding[k],32)
    require(binding["mode"] in ("self_report","reconciled","outside_shortfall"),"mode")
    require(binding["predicate"]==("outside_shortfall" if binding["mode"]=="outside_shortfall" else "reserve_coverage"),"predicate")
    require(binding["direction"] in (FAVORABLE,ADVERSE),"direction")

def prove(left,right,binding,attestor_key):
    """Original public proof interface; discard private audit openings."""
    proof, _ = prove_with_openings(left, right, binding, attestor_key)
    return proof


def prove_with_openings(left,right,binding,attestor_key):
    """Generate proof plus separate PRIVATE openings for an authorized auditor.

    Never serialize blinders into the public proof. Revealing them removes
    commitment hiding (leaving a bounded discrete-log problem); an auditor
    with the rows can recompute and see the exact aggregate amounts.
    """
    _bind(binding)
    require(type(left) is int and type(right) is int and 0<=left<=MAX_TOTAL and 0<=right<=MAX_TOTAL,"aggregate domain")
    favorable=binding["direction"]==FAVORABLE
    delta=(left-right) if favorable else (right-left-1)
    require(0<=delta<LIMIT,"comparison false")
    r,s=random_scalar(),random_scalar()
    A,B=commit(left,r),commit(right,s)
    D=sub(A,B) if favorable else sub(sub(B,A),G)
    d=(r-s if favorable else s-r)%ORDER
    statement={"version":VERSION,"binding":binding,"left":hx(A),"right":hx(B)}
    signed=sign(DOMAIN,statement,attestor_key)
    # Bind attestor signature and all public commitments into Fiat-Shamir.
    transcript=digest(signed)
    proof = {"statement":signed,"ranges":[range_prove(left,r,A,transcript,"left"),
            range_prove(right,s,B,transcript,"right"),range_prove(delta,d,D,transcript,"difference")]}
    return proof, {"left_blind": scalar(r).hex(), "right_blind": scalar(s).hex()}

def verify_proof(proof,expected_binding,attestor_public):
    """Public aggregate comparison only; false on malformed proof.

    Proves values in [0, 2**64-1], NOT the narrower MAX_TOTAL policy cap.
    The latter requires authorized recomputation/openings or a new proof
    profile; do not interpret True as full financial-policy compliance.
    """
    try:
        _bind(expected_binding)
        fields(proof,{"statement","ranges"})
        statement=verify(DOMAIN,proof["statement"],attestor_public)
        fields(statement,{"version","binding","left","right"})
        require(statement["version"]==VERSION and canonical(statement["binding"])==canonical(expected_binding),"binding mismatch")
        A,B=ph(statement["left"]),ph(statement["right"])
        D=sub(A,B) if expected_binding["direction"]==FAVORABLE else sub(sub(B,A),G)
        ranges=proof["ranges"];require(type(ranges) is list and len(ranges)==3,"proof schema")
        transcript=digest(proof["statement"])
        for C,part,r in zip((A,B,D),("left","right","difference"),ranges):range_verify(C,transcript,part,r)
        return True
    except (ValueError,TypeError,KeyError,OverflowError):return False
