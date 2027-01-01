"""Exact conditional outside-shortfall bounds for a FIXED nominal network.

Research-only extension of restricted EN clearing. Outside liabilities are
strictly positive per node, and external resources nonnegative; no endogenous
price, maturities, recovery haircut, inter-edge uncertainty or proof circuit.
"""
from dataclasses import dataclass
from fractions import Fraction
from .clearing import clear,setup,exact


@dataclass(frozen=True)
class Interval:
    lower: Fraction
    upper: Fraction | None

    def __post_init__(self):
        lo=exact(self.lower)
        hi=None if self.upper is None else exact(self.upper)
        if hi is not None and hi<lo:
            raise ValueError("reversed interval")
        object.__setattr__(self,"lower",lo)
        object.__setattr__(self,"upper",hi)

    def contains(self,value):
        v=exact(value)
        return self.lower<=v and (self.upper is None or v<=self.upper)

    def encloses(self,other):
        return (self.lower<=other.lower and (self.upper is None or
                (other.upper is not None and other.upper<=self.upper)))

    @property
    def width(self):
        return None if self.upper is None else self.upper-self.lower


def point(value):
    return Interval(value,value)


def positive_outside(interval):
    """Explicit model restriction o >= one cent, not evidence of completeness."""
    return Interval(max(1,interval.lower),interval.upper)


def shocked(interval,amount):
    a=exact(amount)
    return Interval(max(0,interval.lower-a),None if interval.upper is None else
                    max(0,interval.upper-a))


def bounds(w,resources,outside):
    """Sharp extrema in a rectangular set at fixed nominal internal W.

    Recovery fractions q satisfy q_i=min(1,(x_i+sum_j W_ji q_j)/pbar_i).
    They increase with x and decrease with outside o at fixed W, hence
    sum_i o_i(1-q_i) decreases with x and increases with o. Use corners.
    For unbounded x_hi, saturate at row debt at the favorable corner.
    An unbounded o_hi gives unbounded loss: outside paid <= sum(x_lo).
    """
    if not all(isinstance(v,Interval) for v in (*resources,*outside)):
        raise ValueError("intervals required")
    if any(o.lower<1 for o in outside):
        raise ValueError("model requires outside liabilities >= 1 cent per node")
    xlo=[a.lower for a in resources]; olo=[o.lower for o in outside]
    bar,_,_,_=setup(w,olo,xlo)
    xhi=[a.upper if a.upper is not None else bar[i]
         for i,a in enumerate(resources)]
    lower=clear(w,olo,xhi)["outside_shortfall"]
    if any(o.upper is None for o in outside):
        return Interval(lower,None)
    upper=clear(w,[o.upper for o in outside],xlo)["outside_shortfall"]
    return Interval(lower,upper)


def envelope(intervals):
    """Envelope over explicit finite candidate topologies, not all networks."""
    if not intervals or not all(isinstance(i,Interval) for i in intervals):
        raise ValueError("nonempty interval set required")
    return Interval(min(i.lower for i in intervals),
                    None if any(i.upper is None for i in intervals) else
                    max(i.upper for i in intervals))
