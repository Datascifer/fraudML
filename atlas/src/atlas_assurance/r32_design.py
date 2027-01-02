"""Deterministic hypothetical design arithmetic; no ATLAS data or RNG.

Finite assumed cluster laws, exact multinomial masses and conservative
Hoeffding/IUT pass rule. NOT a locked protocol, power estimate or sample size.
"""
from dataclasses import dataclass
from decimal import Decimal, localcontext, ROUND_FLOOR
from fractions import Fraction as F
from math import comb
import json

VIEWS = 12
NAMES = ("unsupported_reduction", "supported_coverage_difference", "clean_trusted_supported")
SCALES = (VIEWS, VIEWS, 1)
WIDTHS = (2, 2, 1)


@dataclass(frozen=True)
class Cluster:
    strict_unsupported: int
    independent_unsupported: int
    strict_supported: int
    independent_supported: int
    clean_strict_supported: int

    def __post_init__(self):
        vals = (self.strict_unsupported, self.independent_unsupported,
                self.strict_supported, self.independent_supported, self.clean_strict_supported)
        if any(type(v) is not int or not 0 <= v <= VIEWS for v in vals):
            raise ValueError("invalid cluster counts")
        if (self.strict_unsupported+self.strict_supported > VIEWS or
                self.independent_unsupported+self.independent_supported > VIEWS or
                self.clean_strict_supported > min(1, self.strict_supported)):
            raise ValueError("inconsistent cluster counts")

    @property
    def numerators(self):
        return (self.independent_unsupported-self.strict_unsupported,
                self.strict_supported-self.independent_supported,
                self.clean_strict_supported)


@dataclass(frozen=True)
class Gate:
    alpha: F
    minimum_reduction: F
    noninferiority_margin: F
    clean_floor: F

    def __post_init__(self):
        vals = (self.alpha, self.minimum_reduction,
                self.noninferiority_margin, self.clean_floor)
        if any(type(v) is not F for v in vals):
            raise ValueError("gate parameters must be exact fractions")
        if not (0 < self.alpha < F(1, 2) and 0 < self.minimum_reduction < 1
                and 0 <= self.noninferiority_margin < 1 and 0 < self.clean_floor < 1):
            raise ValueError("invalid gate parameters")

    @property
    def boundaries(self):
        return (self.minimum_reduction, -self.noninferiority_margin, self.clean_floor)

    def minimum_sums(self, n):
        """Strict lower-bound > null; integer lattice, high precision arithmetic.

        Add a tiny conservative rounding buffer before flooring. This is not
        an arbitrary-precision verified numerical implementation.
        """
        if type(n) is not int or not 1 <= n <= 10_000:
            raise ValueError("planning cluster count")
        with localcontext() as ctx:
            ctx.prec = 60
            def d(f):
                return Decimal(f.numerator)/Decimal(f.denominator)
            root = ((-d(self.alpha).ln())/(2*Decimal(n))).sqrt()
            return tuple(int(((d(b)+width*root)*n*scale+Decimal("1e-45"))
                             .to_integral_value(rounding=ROUND_FLOOR))+1
                         for b, width, scale in zip(self.boundaries, WIDTHS, SCALES))


def exact_probabilities(atoms, weights, n, gate):
    """Enumerate every multinomial occupancy for exactly three finite atoms.

    All mass calculations are integers (weights/total weight). No generated
    samples, random roots, estimated variance or empirical data. The cutoffs
    use the high-precision numerical implementation in Gate.minimum_sums.
    """
    if (len(atoms) != 3 or len(weights) != 3 or any(type(x) is not Cluster for x in atoms)
            or any(type(w) is not int or w <= 0 for w in weights)):
        raise ValueError("three atoms with positive integer weights")
    if type(n) is not int or not 1 <= n <= 512:
        raise ValueError("enumeration bound 1..512")
    threshold = gate.minimum_sums(n)
    values = [a.numerators for a in atoms]
    powers = [[w**k for k in range(n+1)] for w in weights]
    denom = sum(weights)**n
    marg = [0]*3
    joint = total = 0
    for i in range(n+1):
        choose_i = comb(n, i)*powers[0][i]
        for j in range(n-i+1):
            k = n-i-j
            mass = choose_i*comb(n-i, j)*powers[1][j]*powers[2][k]
            total += mass
            passed = tuple(i*a+j*b+k*c >= t for a,b,c,t in zip(*values,threshold))
            for index, ok in enumerate(passed):
                if ok:
                    marg[index] += mass
            if all(passed):
                joint += mass
    if total != denom:
        raise AssertionError("multinomial probability not normalized")
    m = tuple(F(v,denom) for v in marg)
    p = F(joint,denom)
    lower = max(F(0), sum(m)-2)
    if not lower <= p <= min(m):
        raise AssertionError("joint probability bounds")
    means = tuple(F(sum(w*v for w,v in zip(weights,col)),sum(weights)*scale)
                  for col,scale in zip(zip(*values),SCALES))
    # IUT must be level alpha when any component null holds.
    if any(a <= b for a,b in zip(means,gate.boundaries)) and p > gate.alpha:
        raise AssertionError("hypothetical null law exceeded nominal type I rate")
    return {"means": means, "threshold_sums": threshold, "marginals": m,
            "joint": p, "union_lower": lower, "min_marginal_upper": min(m),
            "null_components": tuple(a <= b for a,b in zip(means,gate.boundaries)),
            "enumerated_occupancies": (n+1)*(n+2)//2}


def omission_bounds(p, k):
    """Fixed k omitted users, common marginal check/detection p.

    Independence yields 1-(1-p)^k; with arbitrary dependence the sharp
    union bounds are p and min(1,kp) for k>0. Not LPOR protocol/security.
    """
    if type(p) is not F or not 0<=p<=1 or type(k) is not int or not 0<=k<=1000:
        raise ValueError("invalid omission assumptions")
    if not k:
        return F(0), F(0), F(0)
    return p, 1-(1-p)**k, min(F(1),k*p)


def hypothetical_report():
    # Illustrative parameters only, not selected from results or recommended.
    gate = Gate(F(1,20), F(1,12), F(1,12), F(1,2))
    laws = {
        "strong_joint_alternative": ((Cluster(0,6,6,3,1), Cluster(1,4,5,3,1),
                                      Cluster(1,2,1,2,0)), (2,1,1)),
        "unsupported_reduction_null_boundary": ((Cluster(1,1,5,3,1), Cluster(1,2,5,3,1),
                                                  Cluster(1,3,5,3,1)), (1,1,1)),
        "supported_coverage_null_boundary": ((Cluster(0,6,2,5,1), Cluster(0,5,3,4,1),
                                              Cluster(0,4,4,3,1)), (1,1,1)),
        "clean_utility_null_boundary": ((Cluster(0,6,6,3,0), Cluster(0,4,5,3,1),
                                         Cluster(0,3,4,2,1)), (2,1,1)),
        "always_abstain": ((Cluster(0,6,0,3,0), Cluster(0,4,0,4,0),
                             Cluster(0,2,0,5,0)), (2,1,1)),
        "sparse_error_benefit_below_boundary": ((Cluster(0,0,5,3,1), Cluster(0,1,5,3,1),
                                                Cluster(0,0,4,2,0)), (2,1,1)),
    }
    def rounded(x):
        return round(float(x), 12)
    scenarios = {}
    for name,(atoms,weights) in laws.items():
        result = []
        for n in (32,128,512):
            row = exact_probabilities(atoms,weights,n,gate)
            result.append({"clusters_hypothetical":n,
                           "mean_endpoints_exact":[str(v) for v in row["means"]],
                           "null_components":list(row["null_components"]),
                           "threshold_sums":list(row["threshold_sums"]),
                           "component_pass_probabilities":[rounded(v) for v in row["marginals"]],
                           "joint_pass_probability":rounded(row["joint"]),
                           "joint_lower_bound_from_marginals":rounded(row["union_lower"]),
                           "joint_upper_bound_from_marginals":rounded(row["min_marginal_upper"]),
                           "enumerated_occupancies":row["enumerated_occupancies"]})
        scenarios[name] = {"atoms":[a.__dict__ for a in atoms], "weights":list(weights), "results":result}
    detect = []
    for p in (F(1,100),F(1,10),F(1,4)):
        for k in (1,5,20):
            lo,ind,hi=omission_bounds(p,k)
            detect.append({"marginal_check_probability":str(p),"omitted_users":k,
                           "perfect_dependence_lower":rounded(lo),
                           "independence":rounded(ind),"arbitrary_dependence_upper":rounded(hi)})
    return {"status":"hypothetical_mathematical_design_only","sample_size_selected":False,
            "protocol_locked":False,"observed_data_used":False,"random_samples_generated":False,
            "endpoints":list(NAMES),"scales":list(SCALES),
            "illustrative_gate":{"alpha":str(gate.alpha),"minimum_reduction":str(gate.minimum_reduction),
                "noninferiority_margin":str(gate.noninferiority_margin),"clean_floor":str(gate.clean_floor)},
            "laws":scenarios,"omission_detectability_sensitivity":detect,
            "probability_precision":"exact integer multinomial mass, reported probabilities rounded to 12 decimals; cutoff evaluated with Decimal precision 60",
            "limitations":["assumed finite laws, not estimated ATLAS distributions",
                "no independent pilot, external review, preregistered thresholds or sample size",
                "independent equal-weight 12-view clusters conditional on frozen calibration",
                "no calibration uncertainty averaged over; distribution-free test conservative",
                "fixed omitted users and perfect detection conditional on check assumed; no LPOR replication"]}


if __name__ == "__main__":
    print(json.dumps(hypothetical_report(),sort_keys=True,indent=2))
