"""Signed input admission, deterministic matching and claim-specific gates.

All outputs remain conditional on source truth, valid scope and independent
control. No oracle, hidden truth, market data or execution authorization.
"""
from atlas_bench.model import digest, canonical
from atlas_constraints.engine import (
    Admission, evaluate_evidence, evaluate_issuer, fields, require,
    FAVORABLE, ADVERSE, INSUFFICIENT,
)
from .signing import SOURCES, GATE, validate_policy, verify_statement, sign, verify, hex_bytes

PREDICATES = ("book_equity", "reserve_coverage", "horizon_liquidity", "prefix_liquidity")
STATES = {FAVORABLE, ADVERSE, INSUFFICIENT}


def rows_at(rows, key):
    return {r[key]:r for r in rows}


def mismatches(issuer, custody, registry):
    """Called only on shape-validated admitted data. No amounts/IDs in reasons."""
    problems = {}
    ia = rows_at(issuer["assets"], "asset_id")
    il = rows_at(issuer["obligations"], "obligation_id")
    ca = rows_at(custody["assets"], "asset_id")
    caps = rows_at(registry["entries"], "obligation_id")
    obs = rows_at(registry["observations"], "obligation_id")

    def note(code, count):
        if count:
            problems[code] = count

    note("CUSTODY_ASSET_ABSENT_FROM_ISSUER", len(ca.keys()-ia.keys()))
    if custody["declares_complete_population"]:
        note("ISSUER_ASSET_ABSENT_FROM_COMPLETE_CUSTODY", len(ia.keys()-ca.keys()))
    note("ASSET_FIELDS_CONFLICT", sum(canonical(ia[k]) != canonical(ca[k]) for k in ia.keys() & ca.keys()))
    note("REGISTRY_LIABILITY_ABSENT_FROM_ISSUER", len(caps.keys()-il.keys()))
    if registry["declares_complete_population"]:
        note("ISSUER_LIABILITY_ABSENT_FROM_COMPLETE_REGISTRY", len(il.keys()-caps.keys()))
    note("OBLIGATION_FIELDS_CONFLICT", sum(canonical(il[k]) != canonical(obs[k]) for k in il.keys() & obs.keys()))
    note("ISSUER_EXCEEDS_CONTRACT_CAP", sum(il[k]["amount_cents"] > caps[k]["cap_cents"] for k in il.keys() & caps.keys()))
    return problems


def evaluate(statements, policy):
    validate_policy(policy)
    fields(statements, set(SOURCES))
    # Missing or invalid envelope never contributes to arithmetic.
    status, accepted, reasons = {}, {}, []
    for role in SOURCES:
        if statements[role] is None:
            status[role] = "MISSING"
            reasons.append(role.upper()+"_MISSING")
            continue
        try:
            payload = verify_statement(role, statements[role], policy)
            if role == "issuer":
                evaluate_issuer(payload, policy["context"])
            else:
                independent = {"registry":None,"custody":None}
                independent[role] = payload
                evaluate_evidence(independent, policy["context"],
                                  admission=Admission(role=="custody",role=="registry"))
            accepted[role] = payload
            if role != "issuer" and not payload["available"]:
                status[role] = "UNAVAILABLE"
                reasons.append(role.upper()+"_UNAVAILABLE")
            else:
                status[role] = "AUTHENTICATED_SCHEMA_VALID"
        except (ValueError, TypeError, KeyError, OverflowError):
            status[role] = "REJECTED"
            reasons.append(role.upper()+"_INVALID")
    independent = {r:accepted.get(r) for r in ("custody","registry")}
    try:
        arithmetic = evaluate_evidence(independent, policy["context"],
            admission=Admission("custody" in accepted, "registry" in accepted))
    except ValueError:
        # Cross-source identity collision or incompatible admitted data.
        arithmetic = None
        reasons.append("INDEPENDENT_SOURCE_CONFLICT")
    # Reconcile each available pair, even if the other source is unavailable.
    disputes = {}
    if "issuer" in accepted:
        empty_cust = {"assets":[], "declares_complete_population":False}
        empty_reg = {"entries":[], "observations":[], "declares_complete_population":False}
        cust = accepted.get("custody", empty_cust)
        reg = accepted.get("registry", empty_reg)
        disputes = mismatches(accepted["issuer"], cust, reg)
        if disputes:
            reasons.append("UNRESOLVED_RECONCILIATION")
    gate_open = not reasons and arithmetic is not None and len(accepted)==3
    claims = {}
    for name in PREDICATES:
        conditional = (arithmetic["prefix_liquidity"]["state"] if name == "prefix_liquidity" else
                       arithmetic["comparisons"][name]["state"]) if arithmetic is not None else INSUFFICIENT
        blocking = list(reasons)
        if conditional == INSUFFICIENT:
            blocking.append("UNDETERMINED_SURPLUS")
        elif gate_open:
            if conditional == FAVORABLE and not accepted["registry"]["declares_complete_population"]:
                blocking.append("LIABILITY_UPPER_NOT_SUPPORTED")
            if conditional == ADVERSE and not accepted["custody"]["declares_complete_population"]:
                blocking.append("ASSET_UPPER_NOT_SUPPORTED")
        state = conditional if gate_open and not blocking else INSUFFICIENT
        claims[name] = {"conditional":conditional, "state":state,
            "support":"CONDITIONAL_SUPPORTED" if state != INSUFFICIENT else "INSUFFICIENT",
            "reasons":sorted(set(blocking))}
    return {"gate":GATE,"scope":digest(policy["context"]),"policy":digest(policy),
            "input_commitment":digest(statements),"source_status":status,
            "disputes":disputes,"claims":claims,"arithmetic":arithmetic,
            "escalate":any(c["state"] != FAVORABLE for c in claims.values()),
            "authorization":"RESEARCH_ONLY_NO_EXECUTION"}


def issue_receipt(statements, policy, verifier_key):
    detail = evaluate(statements, policy)
    # No underlying amounts, IDs or signature payloads in the receipt.
    body = {"schema":"atlas-m4-receipt-v1","scope":detail["scope"],"policy":detail["policy"],
            "input_commitment":detail["input_commitment"],"detail_commitment":digest(detail),
            "claims":detail["claims"],"escalate":detail["escalate"],
            "authorization":"RESEARCH_ONLY_NO_EXECUTION"}
    receipt = sign("receipt", body, verifier_key)
    verify_receipt(receipt, policy)
    return receipt, detail


def verify_receipt(receipt, policy):
    validate_policy(policy)
    body = verify("receipt", receipt, policy["keys"]["verifier"])
    fields(body, {"schema","scope","policy","input_commitment","detail_commitment","claims","escalate","authorization"})
    require(body["schema"]=="atlas-m4-receipt-v1" and body["scope"]==digest(policy["context"]) and
            body["policy"]==digest(policy) and body["authorization"]=="RESEARCH_ONLY_NO_EXECUTION",
            "receipt scope/policy/version mismatch")
    hex_bytes(body["input_commitment"],32)
    hex_bytes(body["detail_commitment"],32)
    fields(body["claims"], set(PREDICATES))
    for claim in body["claims"].values():
        fields(claim, {"conditional","state","support","reasons"})
        require(type(claim["state"]) is str and claim["state"] in STATES and
                type(claim["conditional"]) is str and claim["conditional"] in STATES, "receipt state")
        require(type(claim["reasons"]) is list and all(type(x) is str for x in claim["reasons"]), "receipt reasons")
        require(claim["support"] == ("INSUFFICIENT" if claim["state"]==INSUFFICIENT else "CONDITIONAL_SUPPORTED"),
                "inconsistent receipt support")
        require(claim["state"]==INSUFFICIENT or (claim["state"]==claim["conditional"] and not claim["reasons"]),
                "receipt directional inconsistency")
    require(type(body["escalate"]) is bool and body["escalate"]==any(
        c["state"]!=FAVORABLE for c in body["claims"].values()), "receipt escalation inconsistency")
    return body


def replay_receipt(receipt, statements, policy):
    body = verify_receipt(receipt, policy)
    detail = evaluate(statements, policy)
    require(body["detail_commitment"]==digest(detail) and body["input_commitment"]==digest(statements) and
            body["claims"]==detail["claims"] and body["escalate"]==detail["escalate"], "receipt replay mismatch")
    return detail
