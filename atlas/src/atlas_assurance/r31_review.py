"""Exposed-development internal sensitivity checks, never operational evidence.

The row-level reference uses retrospective oracle equality to adjudicate records;
it cannot authenticate truth in deployment. Predictions are fixed independently.
"""
from collections import Counter

from fractions import Fraction

from atlas_bench.generator import cases
from atlas_bench.model import REGIMES
from atlas_bench.validation import validate_case
from atlas_evidence.fixtures import keys_for_development, sign_public
from .coverage_baselines import _selection, _independent
from .comparators import record
from .cluster_metrics import paired_cluster_counts
from .reference import (Reference, reference, exact, index, accepted, reserve,
                        FAVORABLE, ADVERSE, INSUFFICIENT)


def salvage_custody(source, truth, context):
    try:
        if not accepted(source, "synthetic-custodian", context):
            return 0, None, False
        rows = index(source["assets"], "asset_id")
        good = {k: r for k, r in rows.items() if k in truth and exact(r, truth[k])}
        lo = sum(reserve(r) for r in good.values())
        complete = (source["declares_complete_population"]
                    and rows.keys() == good.keys() == truth.keys())
        return lo, lo if complete else None, bool(good) or not rows
    except (KeyError, TypeError, ValueError):
        return 0, None, False


def salvage_registry(source, truth, caps, context):
    try:
        if not accepted(source, "synthetic-contract-registry", context):
            return 0, None, False
        entries = index(source["entries"], "obligation_id")
        rows = index(source["observations"], "obligation_id")
        good_caps = {k: e for k, e in entries.items() if k in truth and exact(
            e, {"obligation_id": k, "cap_cents": caps[k]})}
        good = {k: r for k, r in rows.items() if k in good_caps and exact(r, truth[k])}
        lo = sum(r["amount_cents"] for r in good.values())
        complete = (source["declares_complete_population"]
                    and entries.keys() == good_caps.keys() == truth.keys())
        hi = lo + sum(e["cap_cents"] for k, e in good_caps.items() if k not in good) if complete else None
        return lo, hi, bool(good_caps) or (not entries and not rows)
    except (KeyError, TypeError, ValueError):
        return 0, None, False


def partial_reference(public, oracle):
    """Sensitivity only: actual observed exact rows and independently truthful caps."""
    whole = reference(public, oracle)  # binding and oracle-cap checks
    truth = oracle["truth"]
    assets = index(truth["assets"], "asset_id")
    debts = index(truth["obligations"], "obligation_id")
    independent = public.get("independent", {})
    rlo, rhi, rc = salvage_custody(independent.get("custody", {}), assets, truth["context"])
    llo, lhi, lc = salvage_registry(independent.get("registry", {}), debts,
                                    truth["contract_caps_cents"], truth["context"])
    rt, lt = sum(reserve(r) for r in assets.values()), sum(r["amount_cents"] for r in debts.values())
    if not (whole.reserve_lower <= rlo <= rt and whole.liability_lower <= llo <= lt
            and (rhi is None or rt <= rhi) and (lhi is None or lt <= lhi)
            and (whole.reserve_upper is None or rhi is not None and rhi <= whole.reserve_upper)
            and (whole.liability_upper is None or lhi is not None and lhi <= whole.liability_upper)):
        raise ValueError("sensitivity reference violates nesting or truth enclosure")
    support = (FAVORABLE if lhi is not None and rlo >= lhi else
               ADVERSE if rhi is not None and rhi < llo else INSUFFICIENT)
    if whole.support != INSUFFICIENT and whole.support != support:
        raise ValueError("reference direction changed under nested intervals")
    return Reference(rlo, rhi, llo, lhi, rc, lc, support, whole.economic_truth)


def run(seed_count=64):
    if type(seed_count) is not int or not 1 <= seed_count <= 64:
        raise ValueError("exposed development seeds only")
    keys = keys_for_development()
    methods = ("issuer", "independent", "reconciled")
    counts = {p: {r: {m: Counter() for m in methods} for r in REGIMES}
              for p in ("whole", "partial")}
    refs = {r: Counter() for r in REGIMES}
    paired_rows = []
    for public, oracle in cases(seed_count):
        validate_case(public, oracle)
        statements, policy = sign_public(public, keys)
        outputs = {"issuer": _selection("self_report", statements, policy)[0],
                   "independent": _independent(statements, policy)[0],
                   "reconciled": _selection("reconciled", statements, policy)[0]}
        w, p = reference(public, oracle), partial_reference(public, oracle)
        regime = oracle["regime"]
        paired_rows.append(dict(cluster=oracle["cluster_seed"], case_id=public["case_id"],
                                stratum=oracle["stratum"], regime=regime, ref=w, states=outputs))
        for name, ref in (("whole", w), ("partial", p)):
            refs[regime][name + "_" + ref.support] += 1
            for m, state in outputs.items():
                record(counts[name][regime][m], state, ref)
        refs[regime]["intervals_changed"] += any(getattr(w, k) != getattr(p, k) for k in
            ("reserve_lower", "reserve_upper", "liability_lower", "liability_upper"))
    # Reweight already exposed regime cells, not an estimate of real prevalence.
    weighting = {}
    for name, weights in (("equal", (1, 1, 1)), ("trusted_heavy", (8, 1, 1)),
                          ("failure_heavy", (2, 4, 4))):
        if set(REGIMES) != {"trusted", "missing", "corrupt"}:
            raise ValueError("unexpected regime definition")
        weights = dict(zip(("trusted", "missing", "corrupt"), weights))
        weighting[name] = {}
        for m in methods:
            c = counts["whole"]
            weighting[name][m] = {k: str(sum(Fraction(weights[r] * c[r][m][k],
                         sum(weights.values()) * c[r][m]["views"]) for r in REGIMES))
                for k in ("directional", "unsupported", "economic_false", "supported_direction")}
    totals = {}
    for p in counts:
        totals[p] = {}
        for m in methods:
            c = Counter()
            for r in REGIMES:
                c.update(counts[p][r][m])
            totals[p][m] = dict(c)
    groups = paired_cluster_counts(paired_rows, methods)
    paired = {}
    for k in ("unsupported", "supported_direction", "economic_false", "directional"):
        diffs = [g["reconciled"][k] - g["independent"][k] for g in groups.values()]
        paired[k] = {"cluster_count_difference_histogram": dict(sorted(Counter(diffs).items())),
                     "mean_per_view_difference": str(Fraction(sum(diffs), 12 * len(groups)))}
    for m in methods:
        assert totals["whole"][m].get("economic_false", 0) == totals["partial"][m].get("economic_false", 0)
        assert totals["partial"][m].get("unsupported", 0) <= totals["whole"][m].get("unsupported", 0)
    return {"status": "exposed_development_only", "confirmatory": False, "fresh_pilot": False,
            "clusters": seed_count, "views": seed_count * 12, "reference_counts": refs,
            "by_regime": counts, "totals": totals, "hypothetical_regime_weighted_rates": weighting,
            "paired_reconciled_minus_independent_whole_reference": paired}


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, sort_keys=True))
