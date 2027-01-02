"""Deterministic outcome report on fixed boundary and already exposed fixtures.

Proofs use fresh random blinders as required, but no fresh benchmark root,
random experiment seed, persistent proof bytes, keys or confidential openings.
"""
from copy import deepcopy
import json
from atlas_bench.generator import make_pair
from atlas_bench.model import canonical, context, digest
from atlas_constraints.engine import FAVORABLE, ADVERSE, INSUFFICIENT
from atlas_evidence.fixtures import fixture_policy, keys_for_development, sign_public
from atlas_evidence.signing import sign
from atlas_systemic import record_risk as legacy_risk, record_risk_v2 as risk
from atlas_systemic.clearing import clear
from atlas_systemic.r5_record_linkage_development import fixtures, bundle_for
from . import proof as legacy, policy_v2 as v2, audit, audit_v2
from .group import ORDER, commit, scalar


def _overflow_candidate(left, right, binding, key):
    """Synthetic signed out-of-domain negative control; normal prover refuses.

    The three initial v2 range proofs are genuine. For a negative cap
    complement, construct a proof for zero, not the required point. This is
    a regression control for checking the extra range, not a soundness proof.
    """
    r, s = 1, 2
    a, b = commit(left, r), commit(right, s)
    good = binding["direction"] == FAVORABLE
    signed = sign(v2.DOMAIN, {"version": v2.VERSION, "cap_cents": v2.CAP,
                  "binding": binding, "left": a.hex(), "right": b.hex()}, key)
    transcript = digest(signed)
    delta = left-right if good else right-left-1
    vals = (left, right, delta, v2.CAP-left, v2.CAP-right)
    blinds = (r, s, (r-s if good else s-r) % ORDER, -r % ORDER, -s % ORDER)
    points = v2._points(a, b, good)
    ranges = [legacy.range_prove(max(0, val), blind,
              target if val >= 0 else commit(0, blind), transcript, part)
              for val, blind, target, part in zip(vals, blinds, points, v2.PARTS)]
    # Exercise the first three independently: all should pass.
    for target, part, proof in zip(points[:3], v2.PARTS[:3], ranges[:3]):
        legacy.range_verify(target, transcript, part, proof)
    return {"statement": signed, "ranges": ranges}


def run():
    keys = keys_for_development()
    key = keys["verifier"]
    pub = fixture_policy(context("r32-fixed"), keys)["keys"]["verifier"]
    binding = dict(scope="0"*64, policy="1"*64, input="2"*64,
                   mode="self_report", predicate="reserve_coverage", direction=FAVORABLE)
    checks = {}
    def check(name, actual, expected=True):
        if type(actual) is not bool or actual != expected:
            raise AssertionError(f"{name}: expected {expected}, got {actual}")
        checks[name] = {"expected": expected, "actual": actual}

    def refuses(name, fn):
        try:
            fn()
        except ValueError:
            check(name, True)
        else:
            check(name, False)

    for name, left, right, direction in (
        ("zero_equal", 0, 0, FAVORABLE),
        ("cap_equal", v2.CAP, v2.CAP, FAVORABLE),
        ("cap_difference", v2.CAP, 0, FAVORABLE),
        ("adverse_one_cent", v2.CAP-1, v2.CAP, ADVERSE),
        ("adverse_max", 0, v2.CAP, ADVERSE),
    ):
        bd = dict(binding, direction=direction)
        p, openings = v2.prove_with_openings(left, right, bd, key)
        check(name, v2.verify_proof(p, bd, pub))
        check(name+"_open", v2.verify_openings(p, openings, left, right, bd, pub))
    for name, left, right, direction in (
        ("left_cap_plus_one", v2.CAP+1, 0, FAVORABLE),
        ("right_cap_plus_one", 0, v2.CAP+1, ADVERSE),
        ("uint64_max", legacy.LIMIT-1, legacy.LIMIT-1, FAVORABLE),
    ):
        bd = dict(binding, direction=direction)
        refuses(name+"_normal_prover", lambda: v2.prove(left, right, bd, key))
        check(name+"_candidate_first_three_valid_but_v2_rejects",
              v2.verify_proof(_overflow_candidate(left, right, bd, key), bd, pub), False)
    for name, left, right, direction in (
        ("negative", -1, 0, ADVERSE), ("bool_endpoint", True, 0, FAVORABLE),
        ("false_favorable", 0, 1, FAVORABLE), ("false_adverse_equality", 1, 1, ADVERSE),
        ("noninteger", 1.0, 0, FAVORABLE),
    ):
        refuses(name, lambda: v2.prove(left, right, dict(binding, direction=direction), key))

    old = legacy.prove(2, 1, binding, key)
    p, openings = v2.prove_with_openings(2, 1, binding, key)
    check("legacy_still_valid", legacy.verify_proof(old, binding, pub))
    check("legacy_rejected_by_v2", v2.verify_proof(old, binding, pub), False)
    check("v2_rejected_by_legacy", legacy.verify_proof(p, binding, pub), False)
    check("wrong_key", v2.verify_proof(p, binding,
          fixture_policy(context("r32-fixed"), keys)["keys"]["issuer"]), False)
    for field in ("scope", "policy", "input"):
        check("wrong_"+field, v2.verify_proof(p, dict(binding, **{field: "3"*64}), pub), False)
    check("wrong_direction", v2.verify_proof(p, dict(binding, direction=ADVERSE), pub), False)

    for name in ("missing_complement", "extra_range", "swap_complements",
                 "invalid_point", "noncanonical_scalar", "signature", "foreign_range",
                 "wrong_cap_resigned", "downgrade_resigned", "extra_field", "bool_cap"):
        q = deepcopy(p)
        if name == "missing_complement": q["ranges"].pop()
        elif name == "extra_range": q["ranges"].append(q["ranges"][0])
        elif name == "swap_complements": q["ranges"][3:5] = q["ranges"][4:2:-1]
        elif name == "invalid_point": q["ranges"][3][0][0] = "ff"*32
        elif name == "noncanonical_scalar": q["ranges"][4][0][1] = ORDER.to_bytes(32, "little").hex()
        elif name == "signature": q["statement"]["signature"] = "00"*64
        elif name == "foreign_range": q["ranges"][3] = v2.prove(2, 1, binding, key)["ranges"][3]
        elif name in ("wrong_cap_resigned", "downgrade_resigned", "bool_cap"):
            body = q["statement"]["body"]
            if name == "wrong_cap_resigned": body["cap_cents"] = legacy.LIMIT-1
            elif name == "downgrade_resigned": body["version"] = legacy.VERSION
            else: body["cap_cents"] = True
            q["statement"] = sign(v2.DOMAIN, body, key)
        else: q["unexpected"] = True
        check(name, v2.verify_proof(q, binding, pub), False)
    check("wrong_opening", v2.verify_openings(p, dict(openings, left_blind=scalar(
        (int.from_bytes(bytes.fromhex(openings["left_blind"]), "little")+1) % ORDER).hex()),
        2, 1, binding, pub), False)
    check("wrong_endpoints", v2.verify_openings(p, openings, 3, 2, binding, pub), False)

    # Existing exposed reserve development fixture; no oracle is passed to path.
    public, _ = next(make_pair(0, "clean"))
    statements, policy = sign_public(public, keys)
    mode = "self_report"
    state, pr, op = audit_v2.make_auditable(mode, statements, policy, key)
    check("reserve_directional", state in (FAVORABLE, ADVERSE))
    check("reserve_authorized_v2", audit_v2.audit_link(pr, op, mode, statements, policy))
    check("reserve_wrong_policy", audit_v2.audit_link(pr, op, mode, statements,
          dict(policy, evaluation_tick=103)), False)
    _, old_pr, old_op = audit.make_auditable(mode, statements, policy, key)
    check("reserve_authorized_no_downgrade", audit_v2.audit_link(old_pr, old_op, mode, statements, policy), False)
    check("reserve_v1_reject_v2", audit.audit_link(pr, op, mode, statements, policy), False)
    check("reserve_abstention_preserved",
          audit_v2.make_auditable("reconciled", statements, policy, key) == (INSUFFICIENT, None, None))

    # Existing fixed R5 clearing fixture and negative control.
    pol, ks, rows = fixtures()
    bundle = bundle_for(pol, ks, rows)
    art = risk.produce(pol, bundle, ks["reviewer"])
    check("network_authorized_v2", risk.verify_authorized(pol, bundle, art))
    prior = legacy_risk.produce(pol, bundle, ks["reviewer"])
    check("network_no_downgrade", risk.verify_authorized(pol, bundle, prior), False)
    check("network_v1_reject_v2", legacy_risk.verify_authorized(pol, bundle, art), False)
    wrong = deepcopy(art)
    wrong["proof"], wrong["openings"] = v2.prove_with_openings(2, 1, art["binding"], ks["reviewer"])
    check("network_wrong_aggregate_public_valid", v2.verify_proof(wrong["proof"], art["binding"],
          pol["keys"]["reviewer"]))
    check("network_wrong_aggregate_unlinked", risk.verify_authorized(pol, bundle, wrong), False)
    truth_rows = legacy_risk.fixture_rows([[0,4],[4,0]], [10,5], [5,5])
    check("hidden_shared_fault_same_ids", legacy_risk.row_ids(truth_rows, 2) == legacy_risk.row_ids(rows, 2))
    w,o,x = legacy_risk.aggregate(truth_rows, 2)
    hidden_truth = clear(w,o,x)["outside_shortfall"]
    check("hidden_shared_fault_still_accepted",
          risk.verify_authorized(pol, bundle, art) and hidden_truth > 0
          and art["receipt"]["body"]["loss"] == [0,1])
    for t, direction in ((3, ADVERSE), (4, FAVORABLE)):
        pol2, ks2, _ = fixtures(threshold=t)
        rs = legacy_risk.fixture_rows([[0,2],[1,0]], [4,1], [0,4])
        b2 = bundle_for(pol2, ks2, rs)
        a2 = risk.produce(pol2, b2, ks2["reviewer"])
        check(f"fractional_boundary_{t}",
              risk.verify_authorized(pol2, b2, a2) and
              a2["receipt"]["body"]["loss"] == [10,3] and a2["binding"]["direction"] == direction)
    return {"scope": "fixed_boundary_and_exposed_development_only", "confirmatory": False,
            "proof_profile": v2.VERSION, "cap_cents": v2.CAP,
            "checks": checks, "checks_passed": len(checks),
            "checks_expected_true": sum(x["expected"] for x in checks.values()),
            "checks_expected_false": sum(not x["expected"] for x in checks.values()),
            "public_proof_canonical_bytes_fixed_comparison": {"v1": len(canonical(old)), "v2": len(canonical(p))},
            "range_count": {"v1": len(old["ranges"]), "v2": len(p["ranges"])},
            "hidden_shared_fault": {"reported_loss": [0,1], "modeled_true_loss": legacy_risk.rational(hidden_truth),
                                    "authorized_accepted": True},
            "limitations": ["no external security review", "not a proof of data truth or completeness",
                            "no fresh root or prospective data", "no public row-to-clearing link",
                            "checks are specified fixtures, not a security probability estimate"]}


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
