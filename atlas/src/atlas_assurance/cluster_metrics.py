"""Paired cluster-resampling diagnostics, not confirmatory inference."""
from collections import Counter
from math import ceil
from random import Random
from .reference import INSUFFICIENT, classify_output
from atlas_bench.model import STRATA, REGIMES

METRICS={
    "directional_coverage":("directional","views"),
    "unsupported_per_view":("unsupported","views"),
    "economic_error_per_view":("economic_false","views"),
    "unsupported_given_direction":("unsupported","directional"),
    "economic_error_given_direction":("economic_false","directional"),
    "supported_coverage":("supported_direction","reference_supported"),
    "directional_coverage_given_support":("directional_on_supported","reference_supported"),
    "appropriate_abstention":("appropriate_abstention","reference_insufficient"),
}


def measure(row,method):
    ref=row["ref"]; state=row["states"][method]
    f=classify_output(state,ref)
    supported=ref.support!=INSUFFICIENT
    directional=state!=INSUFFICIENT
    return Counter(views=1,directional=int(directional),
                   unsupported=int(f["unsupported"]),economic_false=int(f["economic_false"]),
                   supported_direction=int(directional and state==ref.support),
                   reference_supported=int(supported),
                   directional_on_supported=int(directional and supported),
                   reference_insufficient=int(not supported),
                   appropriate_abstention=int(f["appropriate_abstention"]),
                   missed_supported=int(supported and not directional))


def counts(rows,method):
    out=Counter()
    for row in rows:out.update(measure(row,method))
    return dict(out)


def ratio(n,d):
    return n/d if d else None


def rates(c):
    return {name:{"numerator":c.get(n,0),"denominator":c.get(d,0),
                  "rate":ratio(c.get(n,0),c.get(d,0))}
            for name,(n,d) in METRICS.items()}


def paired_cluster_counts(rows,methods):
    """Validate complete 4 x 3 views, unique case IDs, same method names."""
    seen=set(); groups={}; combos=set()
    expected={(s,r) for s in STRATA for r in REGIMES}
    for row in rows:
        i=row["cluster"]; case_id=row["case_id"]
        combo=(i,row["stratum"],row["regime"])
        if (case_id in seen or combo in combos
                or not set(methods)<=set(row["states"])
                or combo[1:] not in expected):
            raise ValueError("duplicate or invalid paired view")
        seen.add(case_id); combos.add(combo)
        group=groups.setdefault(i,{m:Counter() for m in methods})
        for m in methods:group[m].update(measure(row,m))
    if not groups or any({(s,r) for i,s,r in combos if i==g}!=expected for g in groups):
        raise ValueError("each cluster must include every matched stratum/regime")
    return groups


def percentile(x,p):
    """Nearest-rank descriptive percentile, None for empty."""
    if not 0<p<=1:raise ValueError("percentile")
    x=sorted(x)
    return x[ceil(p*len(x))-1] if x else None


def paired_bootstrap(groups,first,second,metric_names,replicates=1000,seed=7303):
    """Resample cluster IDs once per replicate, reusing draws for both methods.

    Differences are second minus first. Ratio of totals, not mean of ratios.
    Undefined denominators are tracked, not imputed. Descriptive on reused data.
    """
    if (type(replicates) is not int or not 1<=replicates<=10000
            or len(groups)<2 or first==second or not metric_names
            or any(m not in METRICS for m in metric_names)):
        raise ValueError("bootstrap settings")
    ids=sorted(groups)
    rng=Random(seed)
    values={m:[] for m in metric_names}
    def aggregate(chosen):
        a,b=Counter(),Counter()
        for i in chosen:
            a.update(groups[i][first]); b.update(groups[i][second])
        return a,b
    a,b=aggregate(ids)
    def delta(a,b,m):
        n,d=METRICS[m]
        x=ratio(a[n],a[d]); y=ratio(b[n],b[d])
        return None if x is None or y is None else y-x
    point={m:delta(a,b,m) for m in metric_names}
    for _ in range(replicates):
        a,b=aggregate([rng.choice(ids) for _ in ids])
        for m in metric_names:
            x=delta(a,b,m)
            if x is not None:values[m].append(x)
    return {m:{"point_difference_second_minus_first":point[m],
               "resampling_p025":percentile(v,.025),
               "resampling_p975":percentile(v,.975),
               "valid_replicates":len(v),"undefined_replicates":replicates-len(v)}
            for m,v in values.items()}
