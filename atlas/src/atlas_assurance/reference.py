"""Method-independent *retrospective* labels on known synthetic development truth.

Never import this evaluator into an operational decision path. Oracle truth is
used to adjudicate source fidelity, not to fill missing observations. The
reference explicitly models a conservative, whole-source exclusion policy.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction

from atlas_bench.model import canonical, digest
from atlas_bench.generator import cases

FAVORABLE, ADVERSE, INSUFFICIENT = "FAVORABLE", "ADVERSE", "INSUFFICIENT"


def exact(a, b):
    return canonical(a) == canonical(b)


def index(rows, key):
    result = {}
    for row in rows:
        k = row[key]
        if not isinstance(k, str) or k in result:
            raise ValueError("invalid or duplicate identifier")
        result[k] = row
    return result


def reserve(row):
    # Independent rational reference; no import of the production arithmetic.
    if not row["eligible"]:
        return 0
    return int(Fraction((row["book_cents"] - row["encumbered_cents"])
                        * (10_000 - row["haircut_bps"]), 10_000))


def faithful(rows, truth):
    return all(k in truth and exact(row, truth[k]) for k, row in rows.items())


def accepted(source, role, context):
    return (source["available"] is True and source["source_id"] == role
            and exact(source["context"], context)
            and type(source["declares_complete_population"]) is bool)


def custody_bounds(source, truth, context):
    try:
        if not accepted(source, "synthetic-custodian", context):
            return 0, None, False
        rows = index(source["assets"], "asset_id")
        complete = source["declares_complete_population"]
        if not faithful(rows, truth) or (complete and rows.keys() != truth.keys()):
            return 0, None, False
        lower = sum(reserve(row) for row in rows.values())
        return lower, lower if complete else None, True
    except (KeyError, TypeError, ValueError):
        return 0, None, False


def liability_bounds(source, truth, caps, context):
    try:
        if not accepted(source, "synthetic-contract-registry", context):
            return 0, None, False
        entries = index(source["entries"], "obligation_id")
        observed = index(source["observations"], "obligation_id")
        complete = source["declares_complete_population"]
        if (not faithful(observed, truth)
                or not observed.keys() <= entries.keys()
                or (complete and entries.keys() != truth.keys())
                or any(k not in truth or not exact(row, {
                    "obligation_id": k, "cap_cents": caps[k]})
                       for k, row in entries.items())):
            return 0, None, False
        lower = sum(row["amount_cents"] for row in observed.values())
        upper = (lower + sum(row["cap_cents"] for k, row in entries.items()
                             if k not in observed)) if complete else None
        return lower, upper, True
    except (KeyError, TypeError, ValueError):
        return 0, None, False


@dataclass(frozen=True)
class Reference:
    reserve_lower: int
    reserve_upper: int | None
    liability_lower: int
    liability_upper: int | None
    custody_admissible: bool
    registry_admissible: bool
    support: str
    economic_truth: str


def reference(public, oracle):
    """Reject mislabeled/different bundles. Only original development fixtures.

    The digest is a binding check, not a signature or an oracle trust guarantee.
    """
    if (oracle["partition"] != "development" or public["case_id"] != oracle["case_id"]
            or digest(public) != oracle["input_digest"]):
        raise ValueError("development bundle binding required")
    truth = oracle["truth"]
    context = truth["context"]
    if not exact(context, public["expected_context"]):
        raise ValueError("scope mismatch")
    assets = index(truth["assets"], "asset_id")
    obligations = index(truth["obligations"], "obligation_id")
    caps = truth["contract_caps_cents"]
    if set(caps) != set(obligations) or any(
        type(caps[k]) is not int or caps[k] < row["amount_cents"]
        for k, row in obligations.items()
    ):
        raise ValueError("invalid oracle contractual caps")
    rtrue = sum(reserve(row) for row in assets.values())
    ltrue = sum(row["amount_cents"] for row in obligations.values())
    independent = public.get("independent", {})
    rlo, rhi, rc = custody_bounds(independent.get("custody", {}), assets, context)
    llo, lhi, lc = liability_bounds(independent.get("registry", {}), obligations,
                                    caps, context)
    if not (rlo <= rtrue and (rhi is None or rtrue <= rhi)
            and llo <= ltrue and (lhi is None or ltrue <= lhi)):
        raise ValueError("oracle outside reference bounds")
    support = (FAVORABLE if lhi is not None and rlo >= lhi else
               ADVERSE if rhi is not None and rhi < llo else INSUFFICIENT)
    return Reference(rlo, rhi, llo, lhi, rc, lc, support,
                     FAVORABLE if rtrue >= ltrue else ADVERSE)


def classify_output(state, ref):
    """Overlapping economic-error/support flags; abstention is not a direction."""
    if state not in (FAVORABLE, ADVERSE, INSUFFICIENT):
        raise ValueError("unknown output state")
    directional = state != INSUFFICIENT
    economic_false = directional and state != ref.economic_truth
    unsupported = directional and state != ref.support
    return dict(economic_false=economic_false, unsupported=unsupported,
                false_or_unsupported=economic_false or unsupported,
                abstention=not directional,
                appropriate_abstention=not directional and ref.support == INSUFFICIENT)


def development_qa(seed_count=64):
    counts = {}
    total = 0
    for public, oracle in cases(seed_count):
        ref = reference(public, oracle)
        c = counts.setdefault(oracle["regime"], Counter())
        c[ref.support] += 1
        c["truth_" + ref.economic_truth] += 1
        c["custody_admissible"] += ref.custody_admissible
        c["registry_admissible"] += ref.registry_admissible
        c["directional_reference_errors"] += (
            ref.support != INSUFFICIENT and ref.support != ref.economic_truth)
        total += 1
    return {"status": "development_only", "seeds": seed_count,
            "views": total, "counts_by_regime": dict(sorted(counts.items())),
            "reference_policy": "R1-draft-v0.1", "confirmatory": False}


if __name__ == "__main__":
    import json
    print(json.dumps(development_qa(), indent=2, sort_keys=True))
