"""Versioned synthetic scope, exact arithmetic, and deterministic sampling."""
from __future__ import annotations

import hashlib
import json

BPS = 10_000
MAX_CENTS = 10**15  # fixture cap, not a regulatory limit
STRATA = ("omission", "asset", "context", "clean")
REGIMES = ("trusted", "missing", "corrupt")
FAMILIES = {
    "omission": ("omit_obligation", "understate_obligation", "negative_obligation"),
    "asset": ("duplicate_asset", "conceal_encumbrance", "inflate_asset"),
    "context": ("stale_epoch", "wrong_entity", "wrong_policy"),
    "clean": ("clean",),
}
CLASSES = ("redemption", "term_funding", "payable")


def canonical(obj) -> bytes:
    """Stable UTF-8 JSON (all monetary numbers must be integers)."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def digest(obj) -> str:
    return hashlib.sha256(canonical(obj)).hexdigest()


def identifier(*components) -> str:
    return digest(["atlas-bench-id-v1", *components])[:32]


class Stream:
    """Domain-separated SHA-256 counter stream and unbiased integer sampling.

    Determinism/reproducibility only; no claim of cryptographic secrecy or
    suitability for production key generation. Distinct stages require
    distinct root material and domain separation.
    """
    def __init__(self, *domain):
        self.domain = list(domain)
        self.counter = 0

    def below(self, n: int) -> int:
        if type(n) is not int or not 0 < n <= 2**256:
            raise ValueError("invalid sampling domain")
        limit = 2**256 - (2**256 % n)
        while True:
            x = int(digest(["atlas-bench-rng-v1", self.domain, self.counter]), 16)
            self.counter += 1
            if x < limit:
                return x % n

    def integer(self, lo: int, hi: int) -> int:
        if lo > hi:
            raise ValueError("empty range")
        return lo + self.below(hi - lo + 1)

    def choice(self, items):
        return items[self.below(len(items))]


def require_int(value, label, minimum=0, maximum=MAX_CENTS):
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError(f"{label}: invalid integer/range")
    return value


def context(entity: str) -> dict:
    return {
        "entity_id": entity, "epoch": 100, "currency": "USD",
        "unit": "cent", "liability_classes": list(CLASSES),
        "valuation_basis": "synthetic_book_minus_encumbrance_then_haircut",
        "rounding": "floor_reserves", "horizon_days": 30,
        "policy_id": "atlas-synthetic-v1",
    }


def asset_reserve(asset: dict) -> int:
    book = require_int(asset["book_cents"], "book")
    enc = require_int(asset["encumbered_cents"], "encumbrance", maximum=book)
    hair = require_int(asset["haircut_bps"], "haircut", maximum=BPS)
    if type(asset["eligible"]) is not bool:
        raise ValueError("eligible not boolean")
    require_int(asset["available_day"], "availability", maximum=3650)
    return (book - enc) * (BPS - hair) // BPS if asset["eligible"] else 0


def snapshot_totals(assets: list, obligations: list, horizon: int = 30) -> dict:
    """Truth-state measures only; not a verifier or a regulatory calculation."""
    book = sum(require_int(a["book_cents"], "book") for a in assets)
    liabilities = sum(require_int(o["amount_cents"], "obligation") for o in obligations)
    reserve = sum(asset_reserve(a) for a in assets)
    cash = sum(asset_reserve(a) for a in assets if a["available_day"] <= horizon)
    due = sum(o["amount_cents"] for o in obligations if o["due_day"] <= horizon)
    return {"assets_cents": book, "liabilities_cents": liabilities,
            "equity_cents": book - liabilities, "reserve_cents": reserve,
            "reserve_surplus_cents": reserve - liabilities,
            "liquid_cents": cash, "due_cents": due,
            "liquidity_surplus_cents": cash - due,
            "economic_coverage": reserve >= liabilities,
            "liquidity_coverage": cash >= due}


def equity_report(assets: list, liabilities: list) -> int:
    # Deliberately permits an inconsistent reported financial population to
    # balance arithmetically. Negative/duplicate records remain visible.
    return sum(a["book_cents"] for a in assets) - sum(o["amount_cents"] for o in liabilities)
