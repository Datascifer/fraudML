"""Development-only reference checks; oracle labels are never engine inputs."""
from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import zip_longest
from pathlib import Path

from atlas_bench.generator import cases
from atlas_bench.validation import json_lines, validate_bundle, validate_case
from .engine import Admission, evaluate_evidence, evaluate_issuer, FAVORABLE, ADVERSE, INSUFFICIENT

PREDICATES = ("book_equity", "reserve_coverage", "horizon_liquidity", "prefix_liquidity")


def reference(t):
    """Independent oracle arithmetic; no engine/generator valuation helper."""
    holdings = t["assets"]
    obligations = t["obligations"]
    book = sum(a["book_cents"] for a in holdings)
    reserve_values = [
        int(Fraction(a["book_cents"]-a["encumbered_cents"]) *
            (1-Fraction(a["haircut_bps"], 10000))) if a["eligible"] else 0
        for a in holdings
    ]
    liability = sum(o["amount_cents"] for o in obligations)
    reserve = sum(reserve_values)
    daily = [
        (sum(v for a, v in zip(holdings, reserve_values) if a["available_day"] <= d),
         sum(o["amount_cents"] for o in obligations if o["due_day"] <= d))
        for d in range(t["context"]["horizon_days"]+1)
    ]
    return {
        "book_equity": (book, liability), "reserve_coverage": (reserve, liability),
        "horizon_liquidity": daily[-1], "prefix_liquidity": daily,
    }


def check_endpoints(result, independent, context):
    """Second implementation of all interval endpoints over fixture evidence.

    Uses rational row valuation; no engine helpers and no truth inputs.
    Checks corrupted inputs' calculations too, even when premises are false.
    """
    custody = independent["custody"]
    registry = independent["registry"]
    holdings = custody["assets"] if custody["available"] else []
    obs = registry["observations"] if registry["available"] else []
    amounts = {o["obligation_id"]: o["amount_cents"] for o in obs}
    # Each registered contract contributes either its exact observed amount
    # or its cap; a missing maturity can be due at any evaluated prefix.
    absent = [e["cap_cents"] for e in registry["entries"] if e["obligation_id"] not in amounts]
    q = [(int(Fraction(a["book_cents"]-a["encumbered_cents"]) *
              Fraction(10000-a["haircut_bps"],10000)) if a["eligible"] else 0,
          a["available_day"]) for a in holdings]
    a_complete = custody["available"] and custody["declares_complete_population"]
    l_complete = registry["available"] and registry["declares_complete_population"]

    def check(comp, assets, due):
        xhi = assets if a_complete else None
        yhi = due + sum(absent) if l_complete else None
        lo = None if yhi is None else assets-yhi
        hi = None if xhi is None else xhi-due
        want = ("FAVORABLE" if lo is not None and lo >= 0 else
                "ADVERSE" if hi is not None and hi < 0 else "INSUFFICIENT")
        got = (comp["resources"]["lower"],comp["resources"]["upper"],
               comp["obligations"]["lower"],comp["obligations"]["upper"],
               comp["surplus_lower"],comp["surplus_upper"],comp["state"])
        if got != (assets,xhi,due,yhi,lo,hi,want):
            raise AssertionError("independent endpoint/state mismatch")
        return want

    liability = sum(amounts.values())
    comps = result["comparisons"]
    check(comps["book_equity"], sum(a["book_cents"] for a in holdings), liability)
    check(comps["reserve_coverage"], sum(value for value,_ in q), liability)
    states = []
    for day, row in enumerate(result["prefix_liquidity"]["by_day"]):
        if day != row["day"]:
            raise AssertionError("day index mismatch")
        states.append(check(row, sum(v for v,t in q if t<=day),
                           sum(o["amount_cents"] for o in obs if o["due_day"]<=day)))
    if len(states) != context["horizon_days"]+1:
        raise AssertionError("day horizon mismatch")
    d = context["horizon_days"]
    check(comps["horizon_liquidity"], sum(v for v,t in q if t<=d),
          sum(o["amount_cents"] for o in obs if o["due_day"]<=d))
    path = "ADVERSE" if "ADVERSE" in states else "FAVORABLE" if set(states)=={"FAVORABLE"} else "INSUFFICIENT"
    if result["prefix_liquidity"]["state"] != path:
        raise AssertionError("prefix aggregation mismatch")
    if result["unobserved_listed_cap_cents"] != sum(absent):
        raise AssertionError("missing cap mismatch")


def inside(bound, n):
    return bound["lower"] <= n and (bound["upper"] is None or n <= bound["upper"])


def signed_inside(comp, n):
    return ((comp["surplus_lower"] is None or comp["surplus_lower"] <= n) and
            (comp["surplus_upper"] is None or n <= comp["surplus_upper"]))


def flags(comp, pair):
    a, l = pair
    return inside(comp["resources"], a) and inside(comp["obligations"], l) and signed_inside(comp, a-l)


def state_truth(result, truth, name):
    if name == "prefix_liquidity":
        p = result[name]
        return p["state"], all(a >= l for a,l in truth[name]), all(
            flags(row, pair) for row, pair in zip(p["by_day"], truth[name], strict=True))
    c = result["comparisons"][name]
    a, l = truth[name]
    return c["state"], a >= l, flags(c, (a,l))


def record(counter, result, truth, name):
    state, favorable, enclosed = state_truth(result, truth, name)
    counter[state] += 1
    counter["truth_favorable"] += favorable
    counter["false_favorable"] += state == FAVORABLE and not favorable
    counter["false_adverse"] += state == ADVERSE and favorable
    counter["outside_bounds"] += not enclosed


def run(pairs, *, seed_count, source):
    evidence = defaultdict(lambda: defaultdict(Counter))
    issuer = defaultdict(Counter)
    corruption = defaultdict(lambda: defaultdict(Counter))
    case_count = 0
    rejection = Counter()
    prefix_gap = Counter()
    source_status = Counter()
    distinct = set()
    for public, oracle in pairs:
        # Expected context is a fixture anchor, not an authenticated source.
        # Both source admissions explicitly assumed for ALL regimes, including corrupt.
        result = evaluate_evidence(public["independent"], public["expected_context"],
                                   admission=Admission(custody=True, registry=True))
        check_endpoints(result, public["independent"], public["expected_context"])
        denied = evaluate_evidence(public["independent"], public["expected_context"],
                                   admission=Admission(custody=False, registry=False))
        if not all(c["state"] == INSUFFICIENT for c in denied["comparisons"].values()) or denied["prefix_liquidity"]["state"] != INSUFFICIENT:
            raise AssertionError("denied sources supplied a decision")
        try:
            self_report = evaluate_issuer(public["issuer"], public["expected_context"])
        except ValueError:
            self_report = None
        # Oracle used only for QA, not passed to engine.
        validate_case(public, oracle)
        truth = reference(oracle["truth"])
        regime = oracle["regime"]
        for name in PREDICATES:
            state, good, enclosed = state_truth(result, truth, name)
            if regime in ("trusted", "missing"):
                if not enclosed or (state == FAVORABLE and not good) or (state == ADVERSE and good):
                    raise AssertionError(f"soundness regression {public['case_id']} {name}")
            if regime == "missing" and state != INSUFFICIENT:
                raise AssertionError("fixture missing-registry state must abstain")
            if regime == "trusted" and result["source_status"]["registry"] == "COMPLETE":
                if state != (FAVORABLE if good else ADVERSE):
                    raise AssertionError("complete trusted state not exact")
            record(evidence[regime][name], result, truth, name)
            if regime == "corrupt":
                record(corruption[oracle["source_corruption"]][name], result, truth, name)
            if self_report is not None:
                record(issuer[name], self_report, truth, name)
        rejection[oracle["family"]] += self_report is None
        source_status[f"{regime}:{result['source_status']['registry']}"] += 1
        if oracle["pair_id"] not in distinct:
            distinct.add(oracle["pair_id"])
            daily = truth["prefix_liquidity"]
            prefix_gap["unique_truths"] += 1
            prefix_gap["terminal_favorable"] += daily[-1][0] >= daily[-1][1]
            prefix_gap["prefix_favorable"] += all(a >= l for a,l in daily)
            prefix_gap["terminal_favorable_early_shortfall"] += (
                daily[-1][0] >= daily[-1][1] and any(a < l for a,l in daily[:-1]))
        case_count += 1
    if case_count != seed_count*12 or len(distinct) != seed_count*4:
        raise AssertionError("design cardinality mismatch")
    def clean(counter):
        return dict(sorted(counter.items()))
    return {
        "status": "pass_development_qa", "source": source,
        "design": "development only; 512-seed sweep includes first 64; not confirmatory",
        "seed_clusters": seed_count, "cases": case_count, "unique_ledgers": len(distinct),
        "all_sources_denied_insufficient_cases": case_count,
        "independent_endpoint_reference_cases": case_count,
        "evidence_by_regime": {reg:{n:clean(c) for n,c in rows.items()} for reg,rows in evidence.items()},
        "corrupt_by_mode": {reg:{n:clean(c) for n,c in rows.items()} for reg,rows in corruption.items()},
        "self_report_only_by_predicate": {n:clean(c) for n,c in issuer.items()},
        "self_report_invalid_by_family": clean(rejection), "source_status": clean(source_status),
        "prefix_truths": clean(prefix_gap),
        "interpretation": "conditional arithmetic; corruption contradicts premises; no M4 gates or proofs; not H1",
    }


def from_bundle(path):
    path = Path(path)
    report = validate_bundle(path)
    return run(zip_longest(json_lines(path/"inputs.jsonl"),json_lines(path/"oracle.jsonl")),
               seed_count=report["independent_seed_clusters"], source="validated_m2_bundle")


def from_generator(n):
    return run(cases(n), seed_count=n, source="m2_generator_stress")
