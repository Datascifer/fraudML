"""Issuer-free synthetic cap attestation profile; not production authorization.

Separate public fixture signer, pinned policy, ordered membership and exact
scope binding. Authentication proves statement origin only, never complete
contract population or economic truth.
"""
import hashlib
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from atlas_bench.model import digest, context, identifier, MAX_CENTS, canonical
from atlas_constraints.engine import fields, integer, require, validate_context
from atlas_evidence.signing import sign, verify, hex_bytes
from .coupled_caps import GroupCap, LiabilityCaps

DOMAIN="atlas-r5-coupled-cap-v1"
GRANULARITY={"aggregate":((0,1,2,3),),"pairs":((0,1),(2,3)),
             "individual":((0,),(1,),(2,),(3,))}


def development_key():
    return Ed25519PrivateKey.from_private_bytes(hashlib.sha256(
        canonical(["ATLAS-PUBLIC-DEVELOPMENT-KEY-NEVER-PRODUCTION","network-cap-v1"])).digest())


def expected_contexts(nodes):
    return [context(identifier("development",s,t,"entity")) for s,t in nodes]


def policy_for(contexts, granularity, public_hex, *, evaluation_tick=102):
    policy={"profile":DOMAIN,"scope":{"expected_contexts":contexts,
                  "claim":"all_benchmark_outside_obligations_excluding_synthetic_internal_W",
                  "population":"complete_contract_origination_inventory",
                  "granularity":granularity},
            "evaluation_tick":evaluation_tick,"max_age_ticks":5,"cap_key":public_hex}
    validate_policy(policy)
    return policy


def validate_policy(policy):
    fields(policy,{"profile","scope","evaluation_tick","max_age_ticks","cap_key"})
    require(policy["profile"]==DOMAIN,"wrong cap profile")
    scope=policy["scope"]
    fields(scope,{"expected_contexts","claim","population","granularity"})
    require(scope["claim"]=="all_benchmark_outside_obligations_excluding_synthetic_internal_W"
            and scope["population"]=="complete_contract_origination_inventory","wrong scope")
    require(scope["granularity"] in GRANULARITY,"unsupported partition")
    contexts=scope["expected_contexts"]
    require(type(contexts) is list and len(contexts)==4,"four expected contexts required")
    for ctx in contexts:validate_context(ctx,ctx)
    require(len({ctx["entity_id"] for ctx in contexts})==4,"duplicate member")
    epochs={ctx["epoch"] for ctx in contexts}
    require(len(epochs)==1,"mixed epochs")
    epoch=next(iter(epochs))
    now=integer(policy["evaluation_tick"],epoch,10**9)
    age=integer(policy["max_age_ticks"],1,3650)
    require(now-epoch<=age,"stale scope")
    hex_bytes(policy["cap_key"],32)
    return epoch


def public_hex(key):
    return key.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw).hex()


def issue(policy, node_ceilings, key, *, numerator=1, denominator=1):
    """Fixture-source generation; node ceilings from contract inventory, not balances.

    A validly signed understated certificate is possible by design. It is a
    semantic corruption stress, not a real signature forgery.
    """
    epoch=validate_policy(policy)
    require(len(node_ceilings)==4,"four cap source totals required")
    for v in node_ceilings:integer(v,1,MAX_CENTS)
    integer(numerator,1,10**6);integer(denominator,numerator,10**6)
    scale=lambda v:v*numerator//denominator
    groups=GRANULARITY[policy["scope"]["granularity"]]
    body={"profile":DOMAIN,"role":"independent_cap_registry",
          "policy":digest(policy),"scope":digest(policy["scope"]),
          "issued_tick":epoch,"expires_tick":epoch+policy["max_age_ticks"],
          "global_ceiling_cents":scale(sum(node_ceilings)),
          "groups":[{"members":list(g),"ceiling_cents":scale(sum(node_ceilings[i] for i in g))}
                    for g in groups]}
    return sign(DOMAIN,body,key)


def admit(statement, policy):
    """Reject invalid authority, scope, freshness, schema, or partition."""
    epoch=validate_policy(policy)
    body=verify(DOMAIN,statement,policy["cap_key"])
    fields(body,{"profile","role","policy","scope","issued_tick","expires_tick",
                 "global_ceiling_cents","groups"})
    require(body["profile"]==DOMAIN and body["role"]=="independent_cap_registry"
            and body["policy"]==digest(policy) and body["scope"]==digest(policy["scope"]),
            "cap authority/policy/scope mismatch")
    issue_tick=integer(body["issued_tick"],epoch,policy["evaluation_tick"])
    integer(body["expires_tick"],max(issue_tick,policy["evaluation_tick"]),
            epoch+policy["max_age_ticks"])
    total=integer(body["global_ceiling_cents"],1,4*MAX_CENTS)
    groups=body["groups"]
    expected=GRANULARITY[policy["scope"]["granularity"]]
    require(type(groups) is list and len(groups)==len(expected),"wrong cap groups")
    result=[]
    for g,members in zip(groups,expected):
        fields(g,{"members","ceiling_cents"})
        require(type(g["members"]) is list and all(type(i) is int for i in g["members"])
                and tuple(g["members"])==members,"wrong group membership")
        result.append(GroupCap(members,integer(g["ceiling_cents"],1,4*MAX_CENTS)))
    caps=LiabilityCaps(total,tuple(result))
    caps.validate_partition(4)
    return caps


def resolve(statement, policy):
    """An absent optional cap contributes no evidence; invalid cap fails closed."""
    validate_policy(policy)  # invalid local authority configuration is a caller error
    if statement is None:
        return "absent",None
    try:
        return "admitted",admit(statement,policy)
    except (ValueError,TypeError,KeyError,OverflowError):
        return "rejected",None


def estimate_attested(w, resources, outside, statement, policy):
    """Safe adapter for optional evidence; rejected/contradictory cap abstains.

    Not an authorization decision. Only absent optional cap falls back to
    uncapped arithmetic; a supplied invalid cap does not silently downgrade.
    """
    from .evidence_bounds import bounds
    from .coupled_caps import coupled_bounds, InconsistentEvidence
    status,caps=resolve(statement,policy)
    if status=="absent":
        return bounds(w,resources,outside),None,status
    if status=="rejected":
        return None,None,status
    try:
        detail=coupled_bounds(w,resources,outside,caps)
        return detail.interval,detail,status
    except InconsistentEvidence:
        return None,None,"inconsistent"
