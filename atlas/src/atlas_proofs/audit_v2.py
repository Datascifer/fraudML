"""Explicit opt-in v2 reserve linkage. The legacy audit is unchanged."""
from atlas_constraints.engine import INSUFFICIENT
from .audit import selection
from .policy_v2 import prove_with_openings, verify_openings


def make_auditable(mode, statements, policy, attestor):
    state, selected = selection(mode, statements, policy)
    if state == INSUFFICIENT:
        return state, None, None
    left, right, binding = selected
    proof, openings = prove_with_openings(left, right, binding, attestor)
    return state, proof, openings


def audit_link(proof, openings, mode, statements, policy):
    """Recompute M3/M4 endpoints, then check v2; fail closed and never fall back."""
    try:
        state, selected = selection(mode, statements, policy)
        if state == INSUFFICIENT:
            return False
        left, right, binding = selected
        return verify_openings(proof, openings, left, right, binding,
                               policy["keys"]["verifier"])
    except (ValueError, TypeError, KeyError, OverflowError):
        return False
