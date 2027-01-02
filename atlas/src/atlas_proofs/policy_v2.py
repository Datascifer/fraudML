"""Opt-in experimental v2 capped aggregate comparison proof.

The v1 proof and all historical call sites remain unchanged. Reuse its
64-bit OR range primitive with a v2-domain signed transcript and distinct
v2 part labels. No fallback to v1; callers must select the expected profile.
Public proof is conditional on the commitments, not record linkage/truth.
"""
from atlas_bench.model import canonical, digest
from atlas_constraints.engine import fields, require, MAX_TOTAL, FAVORABLE
from atlas_evidence.signing import sign, verify
from .group import ORDER, G, base, commit, sub, random_scalar, scalar
from .proof import LIMIT, BITS, _bind, hx, ph, sh, range_prove, range_verify

VERSION = "atlas-ristretto-capped-range-v2"
DOMAIN = "atlas-m5-capped-aggregate-attestation-v2"
# Fixed protocol constant. A change to the engine cap needs a new reviewed
# profile, rather than silently changing the meaning of an old version.
CAP = 10**19
PARTS = ("v2:left", "v2:right", "v2:difference",
         "v2:left-complement", "v2:right-complement")
CAP_POINT = base(CAP)

if not (MAX_TOTAL == CAP < LIMIT and 2 * LIMIT < ORDER):
    raise RuntimeError("v2 financial domain or no-wrap invariant changed")


def _points(a, b, favorable):
    return (a, b, sub(a, b) if favorable else sub(sub(b, a), G),
            sub(CAP_POINT, a), sub(CAP_POINT, b))


def _domain(left, right):
    require(all(type(v) is int and 0 <= v <= CAP for v in (left, right)),
            "v2 endpoint outside capped financial domain")


def prove_with_openings(left, right, binding, attestor_key):
    """Generate public v2 proof and separate confidential aggregate openings."""
    _bind(binding)
    _domain(left, right)
    favorable = binding["direction"] == FAVORABLE
    delta = left-right if favorable else right-left-1
    require(0 <= delta < LIMIT, "comparison false")
    r, s = random_scalar(), random_scalar()
    a, b = commit(left, r), commit(right, s)
    # Snapshot the six flat binding fields (caller mutation cannot change it).
    statement = {"version": VERSION, "cap_cents": CAP,
                 "binding": dict(binding), "left": hx(a), "right": hx(b)}
    signed = sign(DOMAIN, statement, attestor_key)
    transcript = digest(signed)
    values = (left, right, delta, CAP-left, CAP-right)
    blinds = (r, s, (r-s if favorable else s-r) % ORDER,
              (-r) % ORDER, (-s) % ORDER)
    ranges = [range_prove(v, blind, point, transcript, part)
              for v, blind, point, part in
              zip(values, blinds, _points(a, b, favorable), PARTS)]
    return {"statement": signed, "ranges": ranges}, {
        "left_blind": scalar(r).hex(), "right_blind": scalar(s).hex()}


def prove(left, right, binding, attestor_key):
    return prove_with_openings(left, right, binding, attestor_key)[0]


def verify_proof(proof, expected_binding, attestor_public):
    """Verify only v2, the fixed cap, and exact expected aggregate comparison."""
    try:
        _bind(expected_binding)
        fields(proof, {"statement", "ranges"})
        signed = proof["statement"]
        fields(signed, {"body", "signature"})
        body = signed["body"]
        # Validate bounded schema before serializing for signature verification.
        fields(body, {"version", "cap_cents", "binding", "left", "right"})
        require(body["version"] == VERSION and
                type(body["cap_cents"]) is int and body["cap_cents"] == CAP,
                "unsupported profile/cap")
        _bind(body["binding"])
        require(canonical(body["binding"]) == canonical(expected_binding),
                "binding mismatch")
        a, b = ph(body["left"]), ph(body["right"])
        ranges = proof["ranges"]
        require(type(ranges) is list and len(ranges) == len(PARTS),
                "v2 proof schema")
        require(all(type(r) is list and len(r) == BITS for r in ranges),
                "v2 range count")
        verify(DOMAIN, signed, attestor_public)
        transcript = digest(signed)
        points = _points(a, b, expected_binding["direction"] == FAVORABLE)
        for point, part, r in zip(points, PARTS, ranges):
            range_verify(point, transcript, part, r)
        return True
    except (ValueError, TypeError, KeyError, OverflowError):
        return False


def verify_openings(proof, openings, left, right, expected_binding,
                    attestor_public):
    """Authorized reader only: caller MUST independently recompute endpoints.

    This checks commitments against supplied endpoints, not source truth,
    population completeness, clearing, or the authorization of the caller.
    """
    try:
        _domain(left, right)
        fields(openings, {"left_blind", "right_blind"})
        if not verify_proof(proof, expected_binding, attestor_public):
            return False
        body = proof["statement"]["body"]
        return (ph(body["left"]) == commit(left, sh(openings["left_blind"]))
                and ph(body["right"]) == commit(right, sh(openings["right_blind"])))
    except (ValueError, TypeError, KeyError, OverflowError):
        return False
