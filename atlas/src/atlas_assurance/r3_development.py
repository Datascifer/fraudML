"""Reproducible R3 design diagnostic; no root creation or confirmation."""
import json
from .calibration import reused_development, METHODS, RATES
from .cluster_metrics import counts,rates,paired_cluster_counts,paired_bootstrap
from atlas_bench.model import REGIMES, STRATA


def run(seed_count=64,replicates=1000):
    cutoffs,rows=reused_development(seed_count)
    methods=["strict_reconciled"]+list(cutoffs)
    groups=paired_cluster_counts(rows,methods)
    summary={m:rates(counts(rows,m)) for m in methods}
    by_regime={r:{m:rates(counts([x for x in rows if x["regime"]==r],m))
                  for m in methods} for r in REGIMES}
    by_stratum={s:{m:rates(counts([x for x in rows if x["stratum"]==s],m))
                  for m in methods} for s in STRATA}
    clean=[x for x in rows if x["stratum"]=="clean" and x["regime"]=="trusted"]
    # Apply fixed cutoff, report actual coverage, never force matched eval counts.
    # Compare prioritized vs conventional independent at every illustrative rate.
    endpoints=("directional_coverage","unsupported_per_view","economic_error_per_view",
               "unsupported_given_direction","economic_error_given_direction","supported_coverage")
    comparisons={}
    if len(groups)>=2:
        for r in RATES:
            a=f"independent_margin_{r}";b=f"reconciliation_priority_{r}"
            comparisons[f"{a}__{b}"]=paired_bootstrap(groups,a,b,endpoints,replicates)
    return {"status":"reused_development_diagnostic_only","confirmatory":False,
            "fresh_pilot":False,"seed_clusters":seed_count,
            "calibration_clusters":seed_count//2,"evaluation_clusters":len(groups),
            "evaluation_views":len(rows),"split":"public seeds [0,n/2) calibration, [n/2,n) evaluation; all seen in prior research",
            "rates_percent_illustrative":list(RATES),
            "cutoffs":{m:c.summary() for m,c in cutoffs.items()},
            "evaluation":summary,"by_regime":by_regime,"by_stratum":by_stratum,
            "clean_trusted":{m:rates(counts(clean,m)) for m in methods},
            "paired_cluster_resampling":comparisons,"resampling_replicates":replicates,
            "limitations":["not fresh data or independent calibration/validation; all seeds previously used",
                           "scores rank evidence, not calibrated probabilities or authorization",
                           "cutoffs fitted without reference labels; evaluation coverage can differ",
                           "percentile ranges are descriptive resampling variation, not confirmatory confidence intervals",
                           "no claim of superior economic accuracy, private proof linkage or source truth"]}


if __name__=="__main__":
    print(json.dumps(run(),indent=2,sort_keys=True))
