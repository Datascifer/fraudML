"""Integer-cent financial constraints on admitted synthetic evidence.

Trust, scope completeness, contractual caps and values are premises, not
proved facts. M4 must establish admission/reconciliation and final gates.
None on a nonnegative upper bound means +infinity; on a signed surplus
lower bound it means -infinity. Invalid admitted data raises ValueError.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

from atlas_bench.model import BPS, CLASSES, MAX_CENTS, canonical, context

MAX_RECORDS = 10_000
MAX_TOTAL = MAX_CENTS * MAX_RECORDS
FAVORABLE, ADVERSE, INSUFFICIENT = "FAVORABLE", "ADVERSE", "INSUFFICIENT"
ASSET_FIELDS = {"asset_id", "kind", "book_cents", "encumbered_cents", "haircut_bps", "eligible", "available_day"}
OBLIGATION_FIELDS = {"obligation_id", "class", "amount_cents", "due_day", "counterparty_id"}
ASSET_KINDS = {"cash", "treasury", "restricted_treasury", "receivable", "term_asset"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def integer(v, lo=0, hi=MAX_CENTS):
    require(type(v) is int and lo <= v <= hi, "integer outside allowed range")
    return v


def fields(obj, expected):
    require(type(obj) is dict and set(obj) == expected, "invalid record fields")


def identity(v):
    require(type(v) is str and 0 < len(v) <= 128 and v.isascii(), "invalid identifier")
    require(all(c.isalnum() or c in "_-." for c in v), "invalid identifier characters")
    return v


def boolean(v):
    require(type(v) is bool, "expected boolean")
    return v


def validate_context(expected, actual):
    """Only the fixed M2 scope is supported. The expected entity is caller-supplied."""
    require(type(expected) is dict and "entity_id" in expected, "invalid expected context")
    entity = identity(expected["entity_id"])
    expected_bytes = canonical(context(entity))
    require(canonical(expected) == expected_bytes, "unsupported expected context")
    require(canonical(actual) == expected_bytes, "context mismatch")


@dataclass(frozen=True)
class Bound:
    lower: int
    upper: int | None

    def __post_init__(self):
        integer(self.lower, hi=MAX_TOTAL)
        if self.upper is not None:
            integer(self.upper, self.lower, MAX_TOTAL)


@dataclass(frozen=True)
class Comparison:
    resources: Bound
    obligations: Bound
    surplus_lower: int | None
    surplus_upper: int | None
    state: str


def compare(resources: Bound, obligations: Bound) -> Comparison:
    """Exact enclosure and strongest sign verdict from the rectangular bounds."""
    lo = None if obligations.upper is None else resources.lower - obligations.upper
    hi = None if resources.upper is None else resources.upper - obligations.lower
    state = FAVORABLE if lo is not None and lo >= 0 else (
        ADVERSE if hi is not None and hi < 0 else INSUFFICIENT)
    return Comparison(resources, obligations, lo, hi, state)


def exact(value):
    return Bound(value, value)


@dataclass(frozen=True)
class Asset:
    book: int
    reserve: int
    day: int


def asset(row):
    fields(row, ASSET_FIELDS)
    identity(row["asset_id"])
    require(type(row["kind"]) is str and row["kind"] in ASSET_KINDS, "unknown asset kind")
    b = integer(row["book_cents"])
    e = integer(row["encumbered_cents"], hi=b)
    h = integer(row["haircut_bps"], hi=BPS)
    eligible = boolean(row["eligible"])
    day = integer(row["available_day"], hi=3650)
    # Per-row floor is policy, not rounding of a pooled sum.
    return Asset(b, (b-e)*(BPS-h)//BPS if eligible else 0, day)


def obligation(row):
    fields(row, OBLIGATION_FIELDS)
    identity(row["obligation_id"])
    identity(row["counterparty_id"])
    require(type(row["class"]) is str and row["class"] in CLASSES, "unknown liability class")
    day = integer(row["due_day"], hi=3650)
    require(row["class"] != "redemption" or day == 0, "redemption maturity must be zero")
    return integer(row["amount_cents"]), day


def cap(row):
    fields(row, {"obligation_id", "cap_cents"})
    identity(row["obligation_id"])
    return integer(row["cap_cents"])


def index(rows, key, parse):
    require(type(rows) is list and len(rows) <= MAX_RECORDS, "row limit/type")
    result = {}
    for row in rows:
        parsed = parse(row)
        k = row[key]
        require(k not in result, "duplicate economic identifier")
        result[k] = parsed
    return result


def source_flags(source):
    available = boolean(source["available"])
    complete = boolean(source["declares_complete_population"])
    require(available or not complete, "unavailable source claims completeness")
    return available, complete


@dataclass(frozen=True)
class Admission:
    """Explicit caller premise; defaults are intentionally absent.

    True means the respective source is assumed authentic, truthful,
    non-overlapping, in scope and its asserted population/caps are valid.
    It does not infer admission from source_id or a self-declared flag.
    """
    custody: bool
    registry: bool

    def __post_init__(self):
        boolean(self.custody)
        boolean(self.registry)


def custody_data(source, expected, admitted):
    if not admitted:
        return {}, False, "NOT_ADMITTED"
    fields(source, {"source_id", "context", "available", "declares_complete_population", "assets"})
    require(source["source_id"] == "synthetic-custodian", "unrecognized custody source")
    validate_context(expected, source["context"])
    available, complete = source_flags(source)
    rows = index(source["assets"], "asset_id", asset)
    require(available or not rows, "unavailable custody has records")
    if not available:
        return {}, False, "UNAVAILABLE"
    return rows, complete, "COMPLETE" if complete else "OPEN_POPULATION"


def registry_data(source, expected, admitted):
    if not admitted:
        return {}, {}, False, "NOT_ADMITTED"
    fields(source, {"source_id", "context", "available", "declares_complete_population", "entries", "observations"})
    require(source["source_id"] == "synthetic-contract-registry", "unrecognized registry source")
    validate_context(expected, source["context"])
    available, complete = source_flags(source)
    caps = index(source["entries"], "obligation_id", cap)
    obs = index(source["observations"], "obligation_id", obligation)
    require(available or not (caps or obs), "unavailable registry has records")
    require(obs.keys() <= caps.keys(), "observations outside registry")
    require(all(amount <= caps[k] for k, (amount, _) in obs.items()), "observed liability exceeds cap")
    if not available:
        return {}, {}, False, "UNAVAILABLE"
    status = ("COMPLETE" if obs.keys() == caps.keys() else "BOUNDED_PARTIAL") if complete else "OPEN_POPULATION"
    return caps, obs, complete, status


def summarize(assets, observed, caps, complete_assets, complete_liabilities, horizon):
    book = sum(a.book for a in assets.values())
    reserves = sum(a.reserve for a in assets.values())
    balance = sum(a for a, _ in observed.values())
    # Unobserved listed contracts have [0, cap], including unknown maturity.
    # An open registry may have additional unlisted obligations without a cap.
    missing = sum(caps[k] for k in caps.keys() - observed.keys())
    upper = balance + missing if complete_liabilities else None
    liability = Bound(balance, upper)
    comparisons = {
        "book_equity": compare(Bound(book, book if complete_assets else None), liability),
        "reserve_coverage": compare(Bound(reserves, reserves if complete_assets else None), liability),
    }
    prefix = []
    for day in range(horizon+1):
        cash = sum(a.reserve for a in assets.values() if a.day <= day)
        due = sum(a for a, d in observed.values() if d <= day)
        # Missing maturities are allowed to fall on any day, including today.
        prefix.append(compare(Bound(cash, cash if complete_assets else None),
                              Bound(due, due + missing if complete_liabilities else None)))
    comparisons["horizon_liquidity"] = prefix[-1]
    path_state = (ADVERSE if any(p.state == ADVERSE for p in prefix) else
                  FAVORABLE if all(p.state == FAVORABLE for p in prefix) else INSUFFICIENT)
    return {
        "comparisons": {k: asdict(v) for k, v in comparisons.items()},
        "prefix_liquidity": {
            "state": path_state, "by_day": [dict(day=d, **asdict(p)) for d, p in enumerate(prefix)],
            "first_definite_shortfall_day": next((d for d, p in enumerate(prefix) if p.state == ADVERSE), None),
        },
        "unobserved_listed_cap_cents": missing,
        "authorization": "NOT_EVALUATED_M4",
    }


def evaluate_evidence(independent, expected_context, *, admission: Admission):
    """No issuer or oracle access: compute conditional bounds only."""
    require(isinstance(admission, Admission), "explicit source admission required")
    validate_context(expected_context, expected_context)
    fields(independent, {"registry", "custody"})
    assets, ac, ast = custody_data(independent["custody"], expected_context, admission.custody)
    caps, obs, lc, lst = registry_data(independent["registry"], expected_context, admission.registry)
    require(assets.keys().isdisjoint(caps), "asset and obligation identity collision")
    out = summarize(assets, obs, caps, ac, lc, expected_context["horizon_days"])
    return dict(out, source_status={"custody": ast, "registry": lst},
                premises=asdict(admission), assurance="CONDITIONAL_ARITHMETIC_ONLY")


def evaluate_issuer(issuer, expected_context):
    """Self-reported exact arithmetic, explicitly NOT completeness/ownership evidence."""
    validate_context(expected_context, expected_context)
    fields(issuer, {"context", "assets", "obligations", "reported_equity_cents"})
    validate_context(expected_context, issuer["context"])
    assets = index(issuer["assets"], "asset_id", asset)
    obs = index(issuer["obligations"], "obligation_id", obligation)
    require(assets.keys().isdisjoint(obs), "asset and obligation identity collision")
    eq = integer(issuer["reported_equity_cents"], -MAX_TOTAL, MAX_TOTAL)
    require(eq == sum(a.book for a in assets.values()) - sum(a for a, _ in obs.values()), "reported equity identity mismatch")
    out = summarize(assets, obs, {k: a for k, (a, _) in obs.items()},
                    True, True, expected_context["horizon_days"])
    return dict(out, assurance="SELF_REPORTED_ARITHMETIC_ONLY")
