"""Proposed exact-count, label-blind calibration rule; not a locked protocol.

No root generation or data access. Caller supplies an independent calibration
partition of matched signed candidate decisions and strict-gate directions.
The fixed cutoff transfers unchanged, not an evaluation-set top-k.
"""
from .calibration import Candidate, Cutoff, rank_key
from .reference import FAVORABLE, ADVERSE, INSUFFICIENT


def calibrate_to_strict(matched):
    """Fit independent margin cutoff to strict directional count in calibration.

    Each row is (independent Candidate, strict direction). Only tier-zero
    independent margin is allowed. No truth, reference, outcome or eval count.
    Saturation/zero target are explicit; actual useful coverage is not guaranteed.
    """
    rows = list(matched)
    if not rows:
        raise ValueError("empty calibration partition")
    ids = set()
    available = []
    target = 0
    for row in rows:
        if not isinstance(row, (tuple, list)) or len(row) != 2:
            raise ValueError("expected matched candidate and strict direction")
        c, strict = row
        if (type(c) is not Candidate or c.tier != 0 or
                c.case_id in ids or strict not in (FAVORABLE, ADVERSE, INSUFFICIENT)):
            raise ValueError("invalid or duplicate calibration case")
        ids.add(c.case_id)
        target += strict != INSUFFICIENT
        if c.state != INSUFFICIENT:
            available.append(c)
    count = min(target, len(available))
    if count == 0:
        result = Cutoff(None, "none", len(rows), len(available), target, 0)
    elif count == len(available):
        result = Cutoff(None, "all_available", len(rows), len(available), target, count)
    else:
        result = Cutoff(sorted(map(rank_key, available), reverse=True)[count-1],
                        "threshold", len(rows), len(available), target, count)
    if sum(result.select(c) != INSUFFICIENT for c,_ in rows) != count:
        raise AssertionError("fixed calibration cutoff failed count reproduction")
    return result
