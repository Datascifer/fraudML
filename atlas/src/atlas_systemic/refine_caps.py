"""Exact rational bounded branch-and-bound, fixed nominal W and partition caps."""
from dataclasses import dataclass,replace
from fractions import Fraction
from .coupled_caps import coupled_bounds,feasible,InconsistentEvidence
from .evidence_bounds import Interval


@dataclass(frozen=True)
class Refined:
    interval:Interval
    witness:Fraction
    splits:int
    box_evaluations:int
    active:int
    initial_upper:Fraction
    initial_witness:Fraction

    @property
    def gap(self):return self.interval.upper-self.witness


def refine(w,x,o,caps,budget=8):
    """Maximize loss at x_lo over compact continuous liabilities, safely bracket it.

    Root and each child use certified coupled upper and feasible loss witness.
    Divide widest projected coordinate at rational midpoint; closed children
    cover the parent. Never prune a box whose upper exceeds incumbent.
    Finite budget, no claim convergence rate or global optimum if gap positive.
    """
    if type(budget) is not int or not 0<=budget<=128:raise ValueError("budget in 0..128")
    root=coupled_bounds(w,x,o,caps)
    best=root.feasible_max_witness
    stack=[(tuple(o),root)]
    count=1;splits=0
    while splits<budget:
        stack=[(a,b) for a,b in stack if b.interval.upper>best]
        if not stack:break
        idx=max(range(len(stack)),key=lambda i:stack[i][1].interval.upper)
        box,det=stack.pop(idx)
        f=feasible(box,caps)
        widths=[b-a for a,b in zip(f.lower,f.upper)]
        k=max(range(len(widths)),key=lambda i:widths[i])
        if not widths[k]:
            # Singleton feasible set: exact loss witness must meet bound.
            raise AssertionError("positive gap on singleton")
        mid=(f.lower[k]+f.upper[k])/2
        projected=[Interval(a,b) for a,b in zip(f.lower,f.upper)]
        for child_range in (Interval(f.lower[k],mid),Interval(mid,f.upper[k])):
            child=list(projected);child[k]=child_range;count+=1
            try:r=coupled_bounds(w,x,child,caps)
            except InconsistentEvidence:continue
            # A child outer bound is additionally bounded by its parent's
            # certified upper (the same actual feasible subset).
            upper=min(det.interval.upper,r.interval.upper)
            if upper<r.feasible_max_witness:raise AssertionError("invalid parent bound")
            r=replace(r,interval=Interval(r.interval.lower,upper))
            best=max(best,r.feasible_max_witness)
            if upper>best:stack.append((tuple(child),r))
        splits+=1
    stack=[(a,b) for a,b in stack if b.interval.upper>best]
    upper=max([best]+[r.interval.upper for _,r in stack])
    if upper>root.interval.upper or best<root.feasible_max_witness:
        raise AssertionError("refinement widened certificate")
    return Refined(Interval(root.interval.lower,upper),best,splits,count,len(stack),
                   root.interval.upper,root.feasible_max_witness)
