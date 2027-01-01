"""Label-blind score calibration on *already exposed* development fixtures.

No new pilot/holdout. Fixed per-case cutoffs, not evaluation-set top-k.
The consistency score is a heuristic, not a calibrated probability.
"""
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256

from atlas_bench.model import canonical
from atlas_bench.generator import cases
from atlas_bench.validation import validate_case
from atlas_evidence.fixtures import keys_for_development, sign_public
from .coverage_baselines import _selection, _independent
from .reference import reference, INSUFFICIENT, FAVORABLE, ADVERSE

RATES = (5, 10, 20, 40)  # illustrative operating-point grid only
METHODS = ("issuer_margin", "independent_margin", "reconciliation_priority")


@dataclass(frozen=True)
class Candidate:
    case_id: str
    state: str
    tier: int
    margin: Fraction | None

    def __post_init__(self):
        if (type(self.case_id) is not str or not self.case_id
                or self.state not in (FAVORABLE, ADVERSE, INSUFFICIENT)
                or type(self.tier) is not int or not 0 <= self.tier <= 2):
            raise ValueError("candidate schema")
        if self.state == INSUFFICIENT:
            if self.margin is not None or self.tier != 0:
                raise ValueError("abstention score")
        elif not isinstance(self.margin,Fraction) or not 0 <= self.margin <= 1:
            raise ValueError("directional score")


def margin(endpoints):
    if endpoints is None:
        return None
    a,b=endpoints
    if not all(type(x) is int and x>=0 for x in (a,b)):
        raise ValueError("finite nonnegative endpoints required")
    return Fraction(abs(a-b),max(1,a+b))


def candidate(case_id,state,endpoints,tier=0):
    return Candidate(case_id,state,tier,margin(endpoints))


def public_candidates(public, statements, policy):
    """No oracle or regime labels enter this path. Signed APIs replay per case."""
    case_id=public["case_id"]
    issuer,ie=_selection("self_report",statements,policy)
    independent,ne=_independent(statements,policy)
    gate,_=_selection("reconciled",statements,policy)
    tier=0
    if independent!=INSUFFICIENT:
        if gate==independent:
            tier=2
        elif issuer==independent:
            tier=1
    return {
        "issuer_margin":candidate(case_id,issuer,ie),
        "independent_margin":candidate(case_id,independent,ne),
        "reconciliation_priority":candidate(case_id,independent,ne,tier),
    },gate


def rank_key(c):
    """Total lexicographic order; better tier, margin, deterministic tie rank."""
    if c.state==INSUFFICIENT:
        raise ValueError("cannot rank nondirectional candidate")
    tie=sha256(canonical(["atlas-r3-cutoff-v1",c.case_id])).hexdigest()
    return c.tier,c.margin,tie,c.case_id


@dataclass(frozen=True)
class Cutoff:
    """Only the threshold pair and fixed tie cutoff transfer to new cases."""
    boundary: tuple | None
    mode: str
    training_views: int
    training_available: int
    training_target: int
    training_selected: int

    def select(self,c):
        if c.state==INSUFFICIENT or self.mode=="none":
            return INSUFFICIENT
        if self.mode=="all_available":
            return c.state
        if self.mode!="threshold" or self.boundary is None:
            raise ValueError("unsupported cutoff")
        return c.state if rank_key(c)>=self.boundary else INSUFFICIENT

    def summary(self):
        b=self.boundary
        return {"mode":self.mode,"training_views":self.training_views,
                "training_available":self.training_available,
                "training_target":self.training_target,"training_selected":self.training_selected,
                "cutoff":None if b is None else {"tier":b[0],
                    "relative_margin_numerator":b[1].numerator,
                    "relative_margin_denominator":b[1].denominator,
                    "tie_hash":b[2],"tie_case_id":b[3]}}


def calibrate(candidates, percent):
    """Utilize training predictions only; no labels or target evaluation count."""
    if type(percent) is not int or not 0<=percent<=100:
        raise ValueError("coverage percentage")
    rows=list(candidates)
    if not rows or len({r.case_id for r in rows})!=len(rows):
        raise ValueError("training views must be nonempty and unique")
    directions=[r for r in rows if r.state!=INSUFFICIENT]
    target=len(rows)*percent//100
    count=min(target,len(directions))
    if count==0:
        cutoff=Cutoff(None,"none",len(rows),len(directions),target,0)
    elif count==len(directions):
        # Do not apply an arbitrary minimum training score in a saturated case.
        cutoff=Cutoff(None,"all_available",len(rows),len(directions),target,count)
    else:
        boundary=sorted(map(rank_key,directions),reverse=True)[count-1]
        cutoff=Cutoff(boundary,"threshold",len(rows),len(directions),target,count)
    if sum(cutoff.select(r)!=INSUFFICIENT for r in rows)!=count:
        raise AssertionError("calibration does not reproduce target count")
    return cutoff


def reused_development(seed_count=64):
    if type(seed_count) is not int or not 2<=seed_count<=64 or seed_count%2:
        raise ValueError("even public development cluster count 2..64 required")
    keys=keys_for_development()
    # Prior work has seen every seed. This split is a pipeline simulation only.
    training=[]; evaluation=[]; bindings={}
    for public,oracle in cases(seed_count):
        statements,policy=sign_public(public,keys)
        scores,gate=public_candidates(public,statements,policy)
        i=oracle["cluster_seed"]  # only routing; never used in candidate score
        row=(i,public["case_id"],scores,gate)
        (training if i<seed_count//2 else evaluation).append(row)
        bindings[public["case_id"]]=(public,oracle)
    cutoffs={f"{m}_{rate}":calibrate([r[2][m] for r in training],rate)
             for m in METHODS for rate in RATES}
    records=[]
    for i,case_id,scores,gate in evaluation:
        states={"strict_reconciled":gate}
        states.update({f"{m}_{rate}":cutoffs[f"{m}_{rate}"].select(scores[m])
                       for m in METHODS for rate in RATES})
        public,oracle=bindings[case_id]
        validate_case(public,oracle)
        ref=reference(public,oracle)
        records.append({"cluster":i,"case_id":case_id,"stratum":oracle["stratum"],
                        "regime":oracle["regime"],"states":states,"ref":ref})
    if set(r[0] for r in training)&set(r["cluster"] for r in records):
        raise AssertionError("calibration/evaluation cluster overlap")
    return cutoffs, records
