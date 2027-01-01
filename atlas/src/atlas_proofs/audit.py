"""Authorized-reader aggregate linkage, NOT a private row-level proof.

A local auditor receives the complete signed records, policy and private
commitment blinders. No truth oracle. A public verifier does not see these.
Replaying the existing gate is not independent economic data validation.
"""
from atlas_bench.model import digest
from atlas_constraints.engine import (
    evaluate_issuer, FAVORABLE, ADVERSE, INSUFFICIENT, MAX_TOTAL,
    fields, require,
)
from atlas_evidence.signing import verify_statement, validate_policy, SOURCES
from atlas_evidence.reconcile import evaluate
from .proof import verify_proof, prove_with_openings, ph, sh
from .group import commit


def selection(mode, statements, policy):
    """Recompute the precise endpoints using the existing M3/M4 algorithms."""
    validate_policy(policy)
    fields(statements, set(SOURCES))
    if mode == "self_report":
        issuer = verify_statement("issuer", statements["issuer"], policy)
        a = evaluate_issuer(issuer, policy["context"])["comparisons"]["reserve_coverage"]
        state = a["state"]
    elif mode == "reconciled":
        gate = evaluate(statements, policy)
        state = gate["claims"]["reserve_coverage"]["state"]
        if state == INSUFFICIENT:
            return state, None
        a = gate["arithmetic"]["comparisons"]["reserve_coverage"]
    else:
        raise ValueError("unknown reserve mode")
    if state == INSUFFICIENT:
        return state, None
    require(state in (FAVORABLE, ADVERSE), "unknown state")
    left, right = ((a["resources"]["lower"], a["obligations"]["upper"])
                   if state == FAVORABLE else
                   (a["resources"]["upper"], a["obligations"]["lower"]))
    require(all(type(v) is int and 0 <= v <= MAX_TOTAL for v in (left, right)),
            "endpoint domain")
    binding = {"scope":digest(policy["context"]), "policy":digest(policy),
               "input":digest(statements), "mode":mode,
               "predicate":"reserve_coverage", "direction":state}
    return state, (left, right, binding)


def make_auditable(mode, statements, policy, attestor):
    state, selected = selection(mode, statements, policy)
    if selected is None:
        return state, None, None
    left, right, binding = selected
    proof, openings = prove_with_openings(left, right, binding, attestor)
    return state, proof, openings


def audit_link(proof, openings, mode, statements, policy):
    """Check public proof and exact replayed commitment openings; fail closed.

    The recipient must already have authorized access to every relevant
    record. This function does not create an independently trusted attestation.
    """
    try:
        state, selected = selection(mode, statements, policy)
        if state == INSUFFICIENT:
            return False
        left, right, binding = selected
        fields(openings, {"left_blind", "right_blind"})
        if not verify_proof(proof, binding, policy["keys"]["verifier"]):
            return False
        body = proof["statement"]["body"]
        return (ph(body["left"]) == commit(left, sh(openings["left_blind"]))
                and ph(body["right"]) == commit(right, sh(openings["right_blind"])))
    except (ValueError, TypeError, KeyError, OverflowError):
        return False
