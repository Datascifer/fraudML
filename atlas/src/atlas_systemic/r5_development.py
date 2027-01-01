"""Exploratory R5 network linkage on previously exposed ATLAS development data.

One focal ledger, three fully specified synthetic anchors, two explicit
topologies and two fixed shocks. No root generation, confirmation, forecasting,
real exposures, or proof of clearing. Labels introduced only after prediction.
"""
from collections import Counter,defaultdict
from statistics import median
from fractions import Fraction
import json

from atlas_bench.generator import cases
from atlas_bench.validation import validate_case
from atlas_constraints.engine import evaluate_issuer
from atlas_evidence.fixtures import keys_for_development, sign_public
from atlas_evidence.signing import verify_statement
from atlas_evidence.reconcile import evaluate
from atlas_assurance.reference import reference,reserve
from .clearing import clear,exhaustive,topology
from .evidence_bounds import Interval,point,shocked,bounds,envelope,positive_outside

METHODS=("issuer_point","independent_signed","strict_node","role_local","oracle_reference")
CUSTODY_CONFLICTS={"CUSTODY_ASSET_ABSENT_FROM_ISSUER","ISSUER_ASSET_ABSENT_FROM_COMPLETE_CUSTODY",
                   "ASSET_FIELDS_CONFLICT"}
REGISTRY_CONFLICTS={"REGISTRY_LIABILITY_ABSENT_FROM_ISSUER",
                    "ISSUER_LIABILITY_ABSENT_FROM_COMPLETE_REGISTRY",
                    "OBLIGATION_FIELDS_CONFLICT","ISSUER_EXCEEDS_CONTRACT_CAP"}
ROLE_OK="AUTHENTICATED_SCHEMA_VALID"
UNKNOWN=(Interval(0,None),Interval(1,None))
ANCHOR_X=(42_000_000,50_000_000,58_000_000)
ANCHOR_O=(40_000_000,50_000_000,60_000_000)
SHOCKS=(0,12_000_000)


def from_comparison(a):
    x=Interval(a["resources"]["lower"],a["resources"]["upper"])
    o=positive_outside(Interval(a["obligations"]["lower"],a["obligations"]["upper"]))
    return x,o


def public_intervals(statements,policy):
    """Conditional observations only; strict/role-local are new network policies,
    not M4 directional acceptance and not proof of source fidelity."""
    result={"issuer_point":None,"independent_signed":UNKNOWN,
            "strict_node":UNKNOWN,"role_local":UNKNOWN}
    try:
        issuer=verify_statement("issuer",statements["issuer"],policy)
        a=evaluate_issuer(issuer,policy["context"])["comparisons"]["reserve_coverage"]
        result["issuer_point"]=from_comparison(a)
    except (ValueError,TypeError,KeyError,OverflowError):
        pass
    try:
        detail=evaluate(statements,policy)
        if detail["arithmetic"] is None:
            return result
        pair=from_comparison(detail["arithmetic"]["comparisons"]["reserve_coverage"])
        result["independent_signed"]=pair
        status=detail["source_status"]; conflict=set(detail["disputes"])
        if not conflict<=CUSTODY_CONFLICTS|REGISTRY_CONFLICTS:
            # Unknown conflict code must not silently admit a role.
            return result
        if all(status[r]==ROLE_OK for r in ("issuer","custody","registry")) and not conflict:
            result["strict_node"]=pair
        if status["issuer"]==ROLE_OK:
            result["role_local"]=(
                pair[0] if status["custody"]==ROLE_OK and not conflict&CUSTODY_CONFLICTS else UNKNOWN[0],
                pair[1] if status["registry"]==ROLE_OK and not conflict&REGISTRY_CONFLICTS else UNKNOWN[1],
            )
    except (ValueError,TypeError,KeyError,OverflowError):
        pass
    return result


def network(dense):
    w,_=topology(4,dense)
    return [[v*250_000 for v in row] for row in w]  # 15M in/out per node


def embed(focal,shock):
    x,o=focal
    return [shocked(x,shock),*map(point,ANCHOR_X)],[o,*map(point,ANCHOR_O)]


def estimated(w,focal,shock):
    if focal is None:return None
    x,o=embed(focal,shock)
    return bounds(w,x,o)


def truth_point(oracle):
    t=oracle["truth"]
    return sum(reserve(a) for a in t["assets"]),sum(o["amount_cents"] for o in t["obligations"])


def actual(w,t,shock):
    x=[max(0,t[0]-shock),*ANCHOR_X];o=[t[1],*ANCHOR_O]
    r=clear(w,o,x)
    if r["payments"]!=exhaustive(w,o,x):
        raise AssertionError("existing exact solver disagrees with exhaustive default-set reference")
    return r["outside_shortfall"]


def oracle_intervals(public,oracle):
    r=reference(public,oracle)
    return Interval(r.reserve_lower,r.reserve_upper),positive_outside(
        Interval(r.liability_lower,r.liability_upper))


def decimal_cents(v,places=6):
    """Round only reported summaries, half-even, without serializing huge rational denominators."""
    f=Fraction(v)
    if f<0 or type(places) is not int or not 0<=places<=12:
        raise ValueError("nonnegative summary and valid precision required")
    scale=10**places
    q,r=divmod(f.numerator*scale,f.denominator)
    q+=int(2*r>f.denominator or (2*r==f.denominator and q%2==1))
    whole,frac=divmod(q,scale)
    return str(whole) if places==0 else f"{whole}.{frac:0{places}d}"


class Metrics:
    def __init__(self):
        self.c=Counter()
        self.widths=[]
        self.errors=[]
        self.lower_misses=[]
        self.upper_misses=[]

    def add(self,interval,true,ref):
        # true is a point or list of two topology-specific true losses
        truths=[true] if not isinstance(true,list) else true
        self.c["views"]+=1
        if interval is None:
            self.c["unavailable"]+=1
            return
        self.c["available"]+=1
        self.c["positive_lower"]+=interval.lower>0
        self.c["contains_truth"]+=all(interval.contains(t) for t in truths)
        self.c["not_enclosing_reference"]+=not interval.encloses(ref)
        if interval.upper is None:
            self.c["unbounded_upper"]+=1
            self.c["unbounded_positive_lower"]+=interval.lower>0
        else:
            self.c["finite"]+=1
            self.widths.append(interval.width)
        if interval.lower>min(truths):
            self.c["lower_above_truth"]+=1
            self.lower_misses.append(interval.lower-min(truths))
        if interval.upper is not None and interval.upper<max(truths):
            self.c["upper_below_truth"]+=1
            self.upper_misses.append(max(truths)-interval.upper)
        if interval.width==0 and len(truths)==1:
            self.c["point_estimates"]+=1
            self.errors.append(abs(interval.lower-truths[0]))

    def summary(self):
        c={k:self.c[k] for k in ("views","unavailable","available","contains_truth",
              "not_enclosing_reference","unbounded_upper","positive_lower","unbounded_positive_lower","finite","lower_above_truth",
              "upper_below_truth","point_estimates")}
        c["does_not_contain_truth"]=c["available"]-c["contains_truth"]
        def stats(v):
            return None if not v else {"n":len(v),"median_cents":decimal_cents(median(v)),
                    "mean_cents":decimal_cents(sum(v)/len(v)),"max_cents":decimal_cents(max(v))}
        c["finite_width"]=stats(self.widths)
        c["point_abs_error"]=stats(self.errors)
        c["lower_miss"]=stats(self.lower_misses)
        c["upper_miss"]=stats(self.upper_misses)
        return c


def run(seed_count=64):
    if type(seed_count) is not int or not 1<=seed_count<=64:
        raise ValueError("public development seeds 1..64 only")
    keys=keys_for_development()
    nets={name:network(dense) for name,dense in (("ring",False),("dense",True))}
    known=defaultdict(lambda:defaultdict(Metrics))
    topology_set=defaultdict(lambda:defaultdict(Metrics))
    by_shock=defaultdict(lambda:defaultdict(Metrics))
    by_corruption=defaultdict(lambda:defaultdict(Metrics))
    nested_by_regime=defaultdict(Counter)
    truth_by_pair={}
    widths_delta=defaultdict(list)
    topology_gaps=[]
    for public,oracle in cases(seed_count):
        statements,policy=sign_public(public,keys)
        focal=public_intervals(statements,policy)
        # All evaluated intervals derive from observable input only.
        estimates={s:{name:{m:estimated(w,p,s) for m,p in focal.items()}
                     for name,w in nets.items()} for s in SHOCKS}
        validate_case(public,oracle)
        ref=oracle_intervals(public,oracle)
        t=truth_point(oracle)
        assert ref[0].contains(t[0]) and ref[1].contains(t[1])
        regime=oracle["regime"]
        pair_id=oracle["pair_id"]
        for shock in SHOCKS:
            truth={name:actual(w,t,shock) for name,w in nets.items()}
            # Exact truth networks must be identical for three observation regimes.
            k=(pair_id,shock)
            if k in truth_by_pair:
                if truth_by_pair[k]!=truth:raise AssertionError("matched truth changed")
            else:
                truth_by_pair[k]=truth
                topology_gaps.append(abs(truth["ring"]-truth["dense"]))
            ref_results={name:estimated(w,ref,shock) for name,w in nets.items()}
            for name,w in nets.items():
                if not ref_results[name].contains(truth[name]):
                    raise AssertionError("oracle reference failed exact containment")
                estimates[shock][name]["oracle_reference"]=ref_results[name]
                for m,interval in estimates[shock][name].items():
                    known[regime][m].add(interval,truth[name],ref_results[name])
                    by_shock[str(shock)][m].add(interval,truth[name],ref_results[name])
                    if regime=="corrupt":
                        by_corruption[oracle["source_corruption"]][m].add(interval,truth[name],ref_results[name])
                strict=estimates[shock][name]["strict_node"]
                local=estimates[shock][name]["role_local"]
                if not strict.encloses(local):
                    raise AssertionError("role-level evidence must narrow whole-node fallback")
                c=nested_by_regime[regime]
                c["views"]+=1
                c["strict_subset"]+=local!=strict
                c["higher_lower"]+=local.lower>strict.lower
                c["new_finite_upper"]+=strict.upper is None and local.upper is not None
                c["additional_truth_miss"]+=strict.contains(truth[name]) and not local.contains(truth[name])
            ref_envelope=envelope(list(ref_results.values()))
            for m in METHODS:
                intervals=[estimates[shock][name][m] for name in nets]
                env=None if any(i is None for i in intervals) else envelope(intervals)
                topology_set[regime][m].add(env,list(truth.values()),ref_envelope)
                if env is not None and env.width is not None:
                    for i in intervals:
                        widths_delta[m].append(env.width-i.width)
    result={
        "status":"reused_development_only","confirmatory":False,"fresh_pilot":False,
        "seed_clusters":seed_count,"distinct_focal_ledgers":seed_count*4,
        "focal_case_views":seed_count*12,
        "known_topology_views":seed_count*12*len(SHOCKS)*len(nets),
        "two_topology_set_views":seed_count*12*len(SHOCKS),
        "summary_precision":"decimal cents, six fractional digits, half-even; bound checks exact",
        "network_model":{"focal_index":0,"anchor_resources_cents":list(ANCHOR_X),
                         "anchor_outside_liabilities_cents":list(ANCHOR_O),
                         "internal_per_node_cents":15_000_000,"shock_cents":list(SHOCKS),
                         "topologies":list(nets),"outside_floor_cents":1},
        "known_topology":{r:{m:v.summary() for m,v in d.items()} for r,d in known.items()},
        "by_shock":{r:{m:v.summary() for m,v in d.items()} for r,d in by_shock.items()},
        "by_corruption":{r:{m:v.summary() for m,v in d.items()} for r,d in by_corruption.items()},
        "role_local_vs_strict":{r:dict(c) for r,c in nested_by_regime.items()},
        "two_topology_envelope":{r:{m:v.summary() for m,v in d.items()} for r,d in topology_set.items()},
        "topology_truth_gap":{"unique_ledger_shock_pairs":len(topology_gaps),
                              "nonzero":sum(g>0 for g in topology_gaps),
                              "median_cents":decimal_cents(median(topology_gaps)),
                              "max_cents":decimal_cents(max(topology_gaps))},
        "finite_topology_width_increment":{m:{"n":len(v),"median_cents":decimal_cents(median(v)),
                                             "max_cents":decimal_cents(max(v))} for m,v in widths_delta.items()},
        "limitations":["only focal ledger uncertain; anchors and nominal internal claims stipulated exactly",
            "all ledger obligations treated as outside claims and eligible reserve as available external resource; hypothetical one-period stress mapping, not balance-sheet/liquidity reconstruction",
            "issuer point invalid -> unavailable; missing/invalid bounds remain unbounded",
            "signed and network-admission bounds conditional on source truth, not cryptographic or regulatory assurance",
            "oracle reference uses privileged truth only for ex-post source exclusions",
            "topology set exactly ring/dense, no general network reconstruction",
            "no fresh data, no probability of default estimates, no proof of clearing"]
    }
    return result


if __name__=="__main__":
    print(json.dumps(run(),sort_keys=True,indent=2))
