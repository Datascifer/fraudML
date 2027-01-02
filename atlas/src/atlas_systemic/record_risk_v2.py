"""Opt-in capped proof integration with existing conditional record-risk audit.

The existing receipt, source admission and clearing semantics are unchanged.
The receipt does not independently promise a proof profile: the caller selects
this v2 API and the verifier refuses legacy proofs. No public row-level proof.
"""
from math import ceil
from atlas_bench.model import canonical
from atlas_constraints.engine import fields, require
from atlas_evidence.signing import sign, verify
from atlas_proofs.policy_v2 import prove_with_openings, verify_openings
from .clearing import clear
from .record_risk import (RECEIPT, REVIEWER, select, rational, check_witness,
                          receipt_body, make_binding)


def produce(p, bundle, key):
    rows, roles, (w, o, x) = select(p, bundle)
    result = clear(w, o, x)
    payments = [rational(v) for v in result["payments"]]
    loss = result["outside_shortfall"]
    require(check_witness(w, o, x, payments) == loss, "producer witness")
    body = receipt_body(p, bundle, rows, roles, payments, loss)
    receipt = sign(RECEIPT, body, key)
    binding = make_binding(p, bundle, receipt, body["direction"])
    proof, openings = prove_with_openings(p["threshold"], ceil(loss), binding, key)
    return {"receipt": receipt, "binding": binding, "proof": proof, "openings": openings}


def verify_authorized(p, bundle, artifact):
    try:
        fields(artifact, {"receipt", "binding", "proof", "openings"})
        rows, roles, (w, o, x) = select(p, bundle)
        body = verify(RECEIPT, artifact["receipt"], p["keys"][REVIEWER])
        loss = check_witness(w, o, x, body["payments"])
        expected = receipt_body(p, bundle, rows, roles, body["payments"], loss)
        require(canonical(body) == canonical(expected), "receipt mismatch")
        binding = make_binding(p, bundle, artifact["receipt"], expected["direction"])
        require(canonical(artifact["binding"]) == canonical(binding), "proof binding")
        return verify_openings(artifact["proof"], artifact["openings"],
                               p["threshold"], ceil(loss), binding, p["keys"][REVIEWER])
    except (ValueError, TypeError, KeyError, OverflowError, IndexError):
        return False
