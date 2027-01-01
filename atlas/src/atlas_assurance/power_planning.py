"""Hypothetical cluster-level normal-approximation planning only.

No ATLAS observed variance, pilot, root, confirmatory sample size or approved
effect/margin. Each component is a paired cluster mean with an externally
specified positive effect measured away from its null boundary.
"""
from math import ceil, sqrt, isfinite
from statistics import NormalDist

NORMAL=NormalDist()


def required_clusters(sigma,effect,alpha,component_power):
    if (not all(isfinite(x) for x in (sigma,effect,alpha,component_power))
            or not sigma>0 or not effect>0 or not 0<alpha<.5
            or not .5<component_power<1):
        raise ValueError("positive SD/effect and valid one-sided probabilities required")
    return max(2,ceil(((NORMAL.inv_cdf(1-alpha)+NORMAL.inv_cdf(component_power))
                       *sigma/effect)**2))


def marginal_power(n,sigma,effect,alpha):
    if type(n) is not int or n<2:
        raise ValueError("cluster count")
    if (not all(isfinite(x) for x in (sigma,effect,alpha))
            or sigma<=0 or effect<=0 or not 0<alpha<.5):
        raise ValueError("component assumptions")
    return NORMAL.cdf(sqrt(n)*effect/sigma-NORMAL.inv_cdf(1-alpha))


def joint_lower_bound(*marginal):
    """P(all successes) >= max(0, sum(p_i)-(k-1)); any dependence."""
    if not marginal or any(not isfinite(p) or not 0<=p<=1 for p in marginal):
        raise ValueError("marginal probabilities")
    return max(0.,sum(marginal)-(len(marginal)-1))


def scenarios():
    # Deliberately hypothetical input grid, not fitted to any ATLAS results.
    alpha=.05; component=.90
    effects=(.02,.05,.10)
    deviations=(.05,.10,.20)
    rows=[]
    for sigma in deviations:
        for effect in effects:
            n=required_clusters(sigma,effect,alpha,component)
            achieved=marginal_power(n,sigma,effect,alpha)
            rows.append({"assumed_cluster_sd":sigma,"assumed_effect_from_null_boundary":effect,
                         "illustrative_clusters_per_component":n,
                         "implied_normal_approx_component_power":achieved})
    example_components=[(.10,.05),(.20,.05)]
    n=max(required_clusters(s,e,alpha,component) for s,e in example_components)
    powers=[marginal_power(n,s,e,alpha) for s,e in example_components]
    return {"status":"hypothetical_planning_only","pilot_used":False,"sample_size_selected":False,
            "illustrative_one_sided_alpha":alpha,"illustrative_component_power":component,
            "grid":rows,"two_component_example":{"assumptions":example_components,
                "clusters":n,"marginal_powers":powers,"union_bound_joint_power":joint_lower_bound(*powers)},
            "limitations":"Normal approximation with assumed cluster mean SD and distances from null boundaries; not power for conditional ratio outcomes; no finite-sample or calibration uncertainty correction. No recommended sample size. Fresh disjoint pilot and approved effect, margin, estimand and joint-gate simulation needed."}


if __name__=="__main__":
    import json
    print(json.dumps(scenarios(),indent=2,sort_keys=True))
