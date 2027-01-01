"""Partial identification with trusted disclosed minima and known nominal W/x.

Integers are exact cents; the identified extrema are not a claim that every
intermediate rational loss is attainable. Unseen debt is unconstrained unless
an independently justified cap is supplied. No statistical distribution.
"""
from dataclasses import dataclass
from fractions import Fraction
from .clearing import clear, exact
from .evidence_bounds import Interval, bounds, point

@dataclass(frozen=True)
class Identification:
    loss: Interval
    low_world: tuple
    high_world: tuple | None
    classification: str
    opposing_world: tuple | None

def identify(w, x, disclosed, upper, threshold):
    """Min/max and constructive threshold ambiguity witness on a fixed W."""
    n=len(w)
    if not n or len(x)!=n or len(disclosed)!=n or len(upper)!=n:
        raise ValueError("shape")
    if any(type(a) is not int or a<1 for a in disclosed):
        raise ValueError("positive integer disclosed debt")
    if any(b is not None and (type(b) is not int or b<a)
           for a,b in zip(disclosed,upper,strict=True)):
        raise ValueError("invalid independently justified upper")
    if any(type(a) is not int or a<0 for a in x):
        raise ValueError("known resources must be nonnegative integer cents")
    t=exact(threshold)
    low=tuple(disclosed)
    box=bounds(w,[point(a) for a in x],[Interval(a,b) for a,b in zip(low,upper)])
    hi=None if any(b is None for b in upper) else tuple(upper)
    if box.lower>t:
        label="identified_above"; opposite=None
    elif box.upper is not None and box.upper<=t:
        label="identified_at_most"; opposite=None
    else:
        label="not_identified"
        if hi is not None:
            opposite=hi
        else:
            # Sum of outside payments cannot exceed sum external resources.
            # Raise first uncapped coordinate to guarantee outside loss > t.
            candidate=list(low)
            j=upper.index(None)
            candidate[j]+=max(1, int(t+sum(x)-sum(low))+2)
            opposite=tuple(candidate)
        if clear(w,opposite,x)["outside_shortfall"]<=t:
            raise AssertionError("invalid counterworld")
    return Identification(box,low,hi,label,opposite)
