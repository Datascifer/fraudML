"""Matched multi-node evidence outages, on previously exposed R5 development fixtures.

No new seeds, calibration, financial data, external review or confirmation.
Evidence patterns are scenario assignments, not a model of outage probabilities.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
import argparse
import json
from pathlib import Path

from atlas_bench.generator import make_pair
from atlas_bench.model import STRATA, REGIMES
from atlas_bench.validation import validate_case
from atlas_evidence.fixtures import keys_for_development, sign_public
from .clearing import clear, exhaustive
from .evidence_bounds import Interval, bounds, envelope, point, shocked
from .r5_development import (METHODS, Metrics, network, oracle_intervals,
                             public_intervals, truth_point)

PATTERNS = {
    "all_trusted": (),
    "one_missing": ("missing",),
    "two_missing": ("missing", "missing"),
    "four_missing": ("missing",)*4,
    "one_corrupt": ("corrupt",),
    "two_corrupt": ("corrupt", "corrupt"),
    "four_corrupt": ("corrupt",)*4,
    "mixed_missing_corrupt": ("missing", "corrupt"),
}
SHOCKS = {"none": (0,)*4, "single": (12_000_000, 0, 0, 0),
          "common": (12_000_000,)*4}
THRESHOLDS = (0, 12_000_000)


def assignment(pattern, rotation):
    """Nested affected-node sets; label-blind rotation, not optimized selection."""
    if pattern not in PATTERNS or type(rotation) is not int or not 0 <= rotation < 4:
        raise ValueError("invalid evidence pattern/rotation")
    result = ["trusted"]*4
    for i, regime in enumerate(PATTERNS[pattern]):
        result[(i+rotation)%4] = regime
    return tuple(result)


def panels(seed_count):
    """One mixed-stratum panel per seed; separate clean-only sensitivity panel.

    Clean networks have disjoint four-seed groups within the panel; both panels
    reuse clean ledgers and must not be pooled as independent samples.
    """
    if type(seed_count) is not int or not 4 <= seed_count <= 64 or seed_count%4:
        raise ValueError("public seed count must be a multiple of four in 4..64")
    return {
        "mixed_strata": [tuple((s, t) for t in STRATA) for s in range(seed_count)],
        "clean_only": [tuple((s+i, "clean") for i in range(4))
                       for s in range(0, seed_count, 4)],
    }


@dataclass(frozen=True)
class Observation:
    estimates: dict
    reference: tuple
    truth: tuple
    corruption: str


def acquire(seed_count):
    """Generate only already-exposed development fixtures, no external data.

    All public predictions calculated before reading corresponding oracle.
    Never pass oracle/reference into an operational estimation method.
    """
    cache = {}
    keys = keys_for_development()
    for seed in range(seed_count):
        for stratum in STRATA:
            canonical = None
            for public, oracle in make_pair(seed, stratum):
                signed, policy = sign_public(public, keys)
                estimates = public_intervals(signed, policy)
                validate_case(public, oracle)
                truth = truth_point(oracle)
                ref = oracle_intervals(public, oracle)
                if canonical is None:
                    canonical = truth
                if truth != canonical or not all(r.contains(t) for r,t in zip(ref,truth)):
                    raise AssertionError("matched ledger truth or reference invalid")
                cache[seed, stratum, oracle["regime"]] = Observation(
                    estimates, ref, truth, oracle["source_corruption"])
            if any((seed,stratum,r) not in cache for r in REGIMES):
                raise AssertionError("missing matched regime")
    return cache


def estimate(w, pairs, shocks):
    if len(pairs) != len(w) or len(shocks) != len(w):
        raise ValueError("one evidence pair and shock per node")
    if any(p is None for p in pairs):
        return None  # no silent imputation of invalid issuer views
    return bounds(w, [shocked(p[0],s) for p,s in zip(pairs,shocks)],
                  [p[1] for p in pairs])


def actual(w, truths, shocks):
    x = [max(0,t[0]-s) for t,s in zip(truths,shocks)]
    o = [t[1] for t in truths]
    r = clear(w,o,x)
    if r["payments"] != exhaustive(w,o,x):
        raise AssertionError("exact solver disagrees with exhaustive reference")
    return r["outside_shortfall"]


def direction(interval, threshold):
    """Three-way conditional decision; no financial authorization."""
    if interval is None:
        return "unavailable"
    if interval.lower > threshold:
        return "above"
    if interval.upper is not None and interval.upper <= threshold:
        return "at_most"
    return "indeterminate"


class ThresholdMetrics:
    def __init__(self):
        self.c = Counter()

    def add(self, interval, truths, threshold):
        d = direction(interval, threshold)
        self.c["views"] += 1
        self.c[d] += 1
        self.c["false_above"] += d == "above" and any(t <= threshold for t in truths)
        self.c["false_at_most"] += d == "at_most" and any(t > threshold for t in truths)

    def summary(self):
        return {k:self.c[k] for k in ("views","above","at_most","indeterminate",
                                     "unavailable","false_above","false_at_most")}


def check_nesting(strict, local, truths, counters):
    if not strict.encloses(local):
        raise AssertionError("role-local must be nested within strict")
    counters["views"] += 1
    counters["narrower"] += strict != local
    counters["new_finite"] += strict.upper is None and local.upper is not None
    counters["higher_lower"] += local.lower > strict.lower
    counters["additional_miss"] += (all(strict.contains(t) for t in truths) and
                                    not all(local.contains(t) for t in truths))


def ambiguity_example():
    """Same stipulated disclosed inputs, distinct feasible hidden liabilities.

    A mathematical counterexample, not generated/signed institutional records.
    The observed statement (x, W, disclosed o) is identical in both worlds.
    """
    w = [[0,4],[4,0]]
    x = [5,5]
    disclosed = [5,5]
    worlds = [disclosed, [10,5]]
    losses = [actual(w, list(zip(x,o)), (0,0)) for o in worlds]
    box = bounds(w,list(map(point,x)),[Interval(5,None),point(5)])
    assert losses[0] != losses[1] and all(box.contains(t) for t in losses)
    return {"internal_claims_cents":w,"external_resources_cents":x,
            "identical_disclosed_outside_cents":disclosed,
            "latent_outside_worlds_cents":worlds,
            "losses_exact_cents":[str(t) for t in losses],
            "honest_scope_bound":{"lower_cents":str(box.lower),"upper_cents":None},
            "scope":"hypothetical observational equivalence; no actual signed ledger or prevalence"}


def run(seed_count=64):
    groups = panels(seed_count)
    cache = acquire(seed_count)
    nets = {"ring":network(False),"dense":network(True)}
    panel_results = {}
    for panel, networks in groups.items():
        known = defaultdict(lambda: defaultdict(Metrics))
        env_metrics = defaultdict(lambda: defaultdict(Metrics))
        threshold = defaultdict(lambda: defaultdict(lambda: defaultdict(ThresholdMetrics)))
        nested = defaultdict(Counter)
        matched = defaultdict(lambda: defaultdict(Counter))
        by_shock = defaultdict(lambda: defaultdict(lambda: defaultdict(Metrics)))
        pattern_corruption = defaultdict(Counter)
        affected_positions = defaultdict(Counter)
        outage_nesting = defaultdict(Counter)
        truth_cases = 0
        gap = 0
        for index, nodes in enumerate(networks):
            # Same hidden economic network throughout all eight patterns.
            truths = [cache[s,t,"trusted"].truth for s,t in nodes]
            true = {(name,shock):actual(w,truths,sv) for name,w in nets.items()
                    for shock,sv in SHOCKS.items()}
            truth_cases += len(true)
            gap += sum(true["ring",s] != true["dense",s] for s in SHOCKS)
            trusted_baseline = {}
            previous_outage = {}
            for pattern in PATTERNS:
                regimes = assignment(pattern,index%4)
                views = [cache[s,t,r] for (s,t),r in zip(nodes,regimes)]
                if [v.truth for v in views] != truths:
                    raise AssertionError("matched economics changed")
                for i,(r,v) in enumerate(zip(regimes,views)):
                    affected_positions[pattern][f"node_{i}_{r}"] += 1
                    if r == "corrupt":
                        pattern_corruption[pattern][v.corruption] += 1
                for shock,svec in SHOCKS.items():
                    loss_by_top = {}
                    for name,w in nets.items():
                        # Public outputs never depend on reference or hidden truths.
                        loss = {m:estimate(w,[v.estimates[m] for v in views],svec)
                                for m in METHODS if m != "oracle_reference"}
                        ref = estimate(w,[v.reference for v in views],svec)
                        t = true[name,shock]
                        if not ref.contains(t):
                            raise AssertionError("reference failed truth containment")
                        loss["oracle_reference"] = ref
                        loss_by_top[name] = loss
                        check_nesting(loss["strict_node"],loss["role_local"],[t],nested[pattern])
                        for m,ival in loss.items():
                            known[pattern][m].add(ival,t,ref)
                            by_shock[pattern][shock][m].add(ival,t,ref)
                            for limit in THRESHOLDS:
                                threshold[pattern][str(limit)][m].add(ival,[t],limit)
                            key = (name,shock,m)
                            if pattern == "all_trusted":
                                trusted_baseline[key] = ival
                            if pattern in ("all_trusted","one_missing","two_missing","four_missing"):
                                if pattern != "all_trusted":
                                    previous = previous_outage[key]
                                    if ((previous is None) != (ival is None) or
                                        (previous is not None and not ival.encloses(previous))):
                                        raise AssertionError("nested registry outage narrowed bounds")
                                    c_out = outage_nesting[pattern]
                                    c_out["views"] += 1
                                    c_out["strictly_widened"] += previous != ival
                                previous_outage[key] = ival
                            base = trusted_baseline[key]
                            c = matched[pattern][m]
                            c["views"] += 1
                            c["finite_to_unbounded"] += (base is not None and base.upper is not None
                                                        and ival is not None and ival.upper is None)
                            c["new_truth_miss"] += (base is not None and base.contains(t)
                                                    and ival is not None and not ival.contains(t))
                            c["lost_threshold_direction"] += (
                                direction(base,THRESHOLDS[1]) in ("above","at_most") and
                                direction(ival,THRESHOLDS[1]) not in ("above","at_most"))
                    ref_env = envelope([loss_by_top[n]["oracle_reference"] for n in nets])
                    for m in METHODS:
                        vals = [loss_by_top[n][m] for n in nets]
                        ival = None if any(v is None for v in vals) else envelope(vals)
                        env_metrics[pattern][m].add(ival,[true[n,shock] for n in nets],ref_env)
        panel_results[panel] = {
            "networks":len(networks),"unique_topology_shock_truths":truth_cases,
            "known_topology_views":truth_cases*len(PATTERNS),
            "two_topology_envelope_views":len(networks)*len(SHOCKS)*len(PATTERNS),
            "nonzero_topology_gap_pairs":gap,
            "known_topology":{p:{m:v.summary() for m,v in d.items()} for p,d in known.items()},
            "by_shock":{p:{s:{m:v.summary() for m,v in d.items()} for s,d in shocks.items()}
                        for p,shocks in by_shock.items()},
            "two_topology_envelope":{p:{m:v.summary() for m,v in d.items()} for p,d in env_metrics.items()},
            "thresholds_known_topology":{p:{t:{m:v.summary() for m,v in d.items()}
                                          for t,d in limits.items()} for p,limits in threshold.items()},
            "role_local_vs_strict":{p:dict(c) for p,c in nested.items()},
            "nested_registry_outage_checks":{p:dict(c) for p,c in outage_nesting.items()},
            "matched_vs_all_trusted":{p:{m:dict(c) for m,c in d.items()} for p,d in matched.items()},
            "assigned_role_regimes":{p:dict(c) for p,c in affected_positions.items()},
            "assigned_corruption_families":{p:dict(c) for p,c in pattern_corruption.items()},
        }
    return {
        "status":"reused_development_only","fresh_pilot":False,"confirmatory":False,
        "seed_clusters":seed_count,"distinct_development_ledgers":seed_count*len(STRATA),
        "evidence_patterns":{p:list(v) for p,v in PATTERNS.items()},
        "shocks_cents":{s:list(v) for s,v in SHOCKS.items()},
        "thresholds_cents":list(THRESHOLDS),"panels":panel_results,
        "ambiguity_example":ambiguity_example(),
        "limitations":[
            "panels overlap in clean ledgers; no pooling or independent-observation inference",
            "nested joint failures are controlled assignments, not observed correlation or shared-custodian model",
            "same hypothetical fixed internal claims and instant resource mapping as R5; no integrated accounting or observed exposures",
            "outside upper unbounded if any admitted outside upper unknown; threshold direction conditional",
            "clean issuer correct by construction; mixed stratum includes invalid issuer context",
            "oracle reference privileged; no proof of clearing, probability estimate or actual solvency",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, help="write deterministic panel/metadata JSON files")
    args = parser.parse_args()
    result = run()
    if args.output_dir is None:
        print(json.dumps(result,sort_keys=True,indent=2))
        return
    args.output_dir.mkdir(parents=True,exist_ok=True)
    panels_result = result.pop("panels")
    result["panel_files"] = {p:f"R5_MULTINODE_{p.upper()}.json" for p in panels_result}
    (args.output_dir/"R5_MULTINODE_METADATA.json").write_text(
        json.dumps(result,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    for panel,data in panels_result.items():
        # Machine-readable detailed tables; split by panel to avoid enormous blobs.
        # Compact inner tables with one line per top-level key.
        serialized = "{\n"+",\n".join(
            "  "+json.dumps(k)+": "+json.dumps(data[k],sort_keys=True,separators=(",",":"))
            for k in sorted(data))+"\n}\n"
        (args.output_dir/result["panel_files"][panel]).write_text(serialized,encoding="utf-8")


if __name__ == "__main__":
    main()
