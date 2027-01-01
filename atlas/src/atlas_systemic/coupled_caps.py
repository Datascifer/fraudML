"""Conditional exact-arithmetic outer bounds with independent aggregate caps.

Fixed nominal W, positive outside debt, nonnegative external resources.
Caps form a disjoint partition plus global total. Not a general nonlinear
optimizer, legal exposure limit, proof of cap completeness, or ZK protocol.
"""
from dataclasses import dataclass
from fractions import Fraction
from .clearing import clear, exact, setup
from .evidence_bounds import Interval, bounds


class InconsistentEvidence(ValueError):
    """The supplied conditional liability feasible set is empty."""


@dataclass(frozen=True)
class GroupCap:
    members: tuple[int, ...]
    ceiling: Fraction

    def __post_init__(self):
        if (type(self.members) is not tuple or not self.members or
            any(type(i) is not int or i < 0 for i in self.members) or
            tuple(sorted(set(self.members))) != self.members):
            raise ValueError("canonical nonempty distinct group members required")
        object.__setattr__(self,"ceiling",exact(self.ceiling))


@dataclass(frozen=True)
class LiabilityCaps:
    total: Fraction
    groups: tuple[GroupCap, ...]

    def __post_init__(self):
        object.__setattr__(self,"total",exact(self.total))
        if (type(self.groups) is not tuple or not self.groups or
            not all(isinstance(g,GroupCap) for g in self.groups)):
            raise ValueError("group caps required")

    def validate_partition(self,n):
        indices=[i for g in self.groups for i in g.members]
        if sorted(indices)!=list(range(n)):
            raise ValueError("groups must partition all nodes without overlap")

    def contains(self, outside):
        self.validate_partition(len(outside))
        o=list(map(exact,outside))
        return (sum(o)<=self.total and
                all(sum(o[i] for i in g.members)<=g.ceiling for g in self.groups))


@dataclass(frozen=True)
class FeasibleLiabilities:
    lower: tuple[Fraction, ...]
    upper: tuple[Fraction, ...]
    max_total: Fraction
    caps: LiabilityCaps

    def witness(self, order):
        """Construct a feasible allocation attaining max_total, not max loss."""
        n=len(self.lower)
        if sorted(order)!=list(range(n)):
            raise ValueError("allocation order must be a permutation")
        o=list(self.lower)
        group_for={i:k for k,g in enumerate(self.caps.groups) for i in g.members}
        left=[g.ceiling-sum(o[i] for i in g.members) for g in self.caps.groups]
        remaining=self.max_total-sum(o)
        for i in order:
            k=group_for[i]
            increment=min(self.upper[i]-o[i],left[k],remaining)
            o[i]+=increment
            left[k]-=increment
            remaining-=increment
        if remaining or not self.caps.contains(o):
            raise AssertionError("max-total construction failed")
        return tuple(o)


def feasible(outside, caps):
    """Exact projected coordinate maxima and exact max total in this set.

    The minimum liability vector is feasible iff all lower sums fit caps.
    Each projected coordinate max uses the other coordinates at their minima.
    The max-total formula uses disjoint groups plus one global upper cap.
    """
    if not outside or not all(isinstance(v,Interval) for v in outside):
        raise ValueError("nonempty liability intervals required")
    n=len(outside)
    caps.validate_partition(n)
    lo=tuple(v.lower for v in outside)
    if any(v<1 for v in lo):
        raise ValueError("outside liability floor of one cent required")
    if not caps.contains(lo):
        raise InconsistentEvidence("admitted lower obligations exceed cap scope")
    upper=[None]*n
    group_totals=[]
    total_slack=caps.total-sum(lo)
    for g in caps.groups:
        group_lo=sum(lo[i] for i in g.members)
        group_slack=g.ceiling-group_lo
        for i in g.members:
            hi=lo[i]+min(total_slack,group_slack)
            upper[i]=hi if outside[i].upper is None else min(hi,outside[i].upper)
        group_totals.append(min(g.ceiling,sum(upper[i] for i in g.members)))
    total_max=min(caps.total,sum(group_totals))
    result=FeasibleLiabilities(lo,tuple(upper),total_max,caps)
    result.witness(tuple(range(n)))  # constructive exact feasibility check
    return result


@dataclass(frozen=True)
class CoupledBound:
    rectangular: Interval
    interval: Interval
    feasible_max_witness: Fraction
    max_total: Fraction
    paid_at_lower: Fraction
    coordinate_upper: tuple[Fraction, ...]

    @property
    def optimization_gap(self):
        return self.interval.upper-self.feasible_max_witness


def coupled_bounds(w, resources, outside, caps):
    """Safe bound, which need not be the sharp constrained loss maximum.

    For x=x_lo and o>=o_lo, q is nonincreasing in o. Each node's
    residual equity is max(0,x+W^T q-d) and decreases in o, so aggregate
    outside paid = sum x - sum residual equity is nondecreasing in o.
    Thus S <= max_total(o) - outside_paid(x_lo,o_lo).
    Combine with the rectangular projected corner bound. The lower endpoint
    is attained at the original favorable corner (o_lo, saturated x_hi).
    Optional max-total witness allocations bracket the true supremum from
    below; no claim of exact maximization or discrete vertex optimality.
    """
    if not all(isinstance(v,Interval) for v in resources):
        raise ValueError("resource intervals required")
    if len(resources)!=len(outside):
        raise ValueError("resource/liability shape mismatch")
    f=feasible(outside,caps)
    xlo=[v.lower for v in resources]
    # setup explicitly checks W dimensions and regularity
    setup(w,f.lower,xlo)
    rect=bounds(w,resources,[Interval(a,b) for a,b in zip(f.lower,f.upper)])
    paid=clear(w,f.lower,xlo)["outside_paid"]
    safe=min(rect.upper,f.max_total-paid)
    interval=Interval(rect.lower,safe)
    n=len(f.lower)
    # Fixed cyclic and reverse-cyclic allocation orders; not an optimizer.
    orders={tuple((k+i)%n for i in range(n)) for k in range(n)}
    orders|={tuple(reversed(o)) for o in tuple(orders)}
    witness=max(clear(w,f.witness(order),xlo)["outside_shortfall"] for order in sorted(orders))
    if not interval.contains(witness):
        raise AssertionError("constructed feasible loss violates outer bound")
    return CoupledBound(rect,interval,witness,f.max_total,paid,f.upper)
