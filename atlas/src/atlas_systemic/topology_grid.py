"""Exact enumeration of a finite equal-margin exposure lattice, not reconstruction."""
from itertools import product
from fractions import Fraction
from .r5_development import network


def lattice(grid=2):
    """All four-node zero-diagonal nonnegative matrices with row/column sums grid.
    Scale each unit to 15M/grid cents. Grid limited to 1..3, no full polytope claim.
    """
    if type(grid) is not int or not 1<=grid<=3:raise ValueError("grid in 1..3")
    rows=[]
    for i in range(4):
        rows.append([r for r in product(range(grid+1),repeat=4) if not r[i] and sum(r)==grid])
    def visit(prefix,left):
        if len(prefix)==4:
            if not any(left):yield tuple(prefix)
            return
        for r in rows[len(prefix)]:
            if all(a<=b for a,b in zip(r,left)):
                yield from visit(prefix+[r],tuple(b-a for a,b in zip(r,left)))
    units=Fraction(15_000_000,grid)
    return tuple(tuple(tuple(v*units for v in row) for row in mat)
                 for mat in visit([], (grid,)*4))


def candidate_set(grid=2):
    """All lattice matrices plus previous dense comparator if not already present."""
    prior=tuple(tuple(map(tuple,network(d))) for d in (False,True))
    return tuple(sorted(set(lattice(grid))|set(prior)))
