"""Generate synthetic ledger truths, issuer claims, and separate observations.

No M1 reads, calibration, network, credentials, or third-party data.
"""
from __future__ import annotations

from copy import deepcopy

from . import SCHEMA
from .model import (BPS, CLASSES, FAMILIES, REGIMES, STRATA, Stream, asset_reserve,
                    context, digest, equity_report, identifier, snapshot_totals)


def opening_and_journal(seed: int, stratum: str):
    rng = Stream("development", seed, stratum, "ledger")
    entity = identifier("development", seed, stratum, "entity")
    ctx = context(entity)
    def aid(i): return identifier(entity, "asset", i)
    def oid(i): return identifier(entity, "obligation", i)
    # Values in USD cents. All ranges are invented design parameters.
    configs = [
        ("cash", 8_000_000, 25_000_000, 0, True, 0, 0),
        ("cash", 5_000_000, 15_000_000, 0, True, 0, 0),
        ("treasury", 15_000_000, 50_000_000, rng.integer(50, 500), True, 2, 0),
        ("restricted_treasury", 8_000_000, 20_000_000, rng.integer(100, 700), True, 2, 1),
        ("receivable", 5_000_000, 30_000_000, 0, False, 90, 0),
        ("term_asset", 5_000_000, 18_000_000, rng.integer(200, 1000), True, 45, 0),
    ]
    assets=[]
    for i,(kind,lo,hi,cut,eligible,day,restricted) in enumerate(configs):
        book=rng.integer(lo,hi)
        enc=book*rng.integer(3000,9000)//BPS if restricted else 0
        assets.append({"asset_id":aid(i),"kind":kind,"book_cents":book,
                       "encumbered_cents":enc,"haircut_bps":cut,
                       "eligible":eligible,"available_day":day})
    r=sum(asset_reserve(a) for a in assets)
    # Deliberate mix of favorable, adverse and exact/near-boundary truths.
    target=rng.choice(("positive","negative","equal","one_above","one_below"))
    if target=="positive":
        total=r-r*rng.integer(500,3000)//BPS
    elif target=="negative":
        total=r+r*rng.integer(500,3000)//BPS
    elif target=="equal": total=r
    elif target=="one_above": total=r-1
    else: total=r+1
    # Positive integer allocations that sum exactly, no rounding remainder lost.
    weights=[rng.integer(1,100) for _ in range(8)]
    # Guarantee each amount is positive and all remaining cents allocated.
    rem=total-len(weights); den=sum(weights)
    amounts=[1+rem*w//den for w in weights]
    amounts[-1]+=total-sum(amounts)
    liabilities=[]
    caps={}
    for i,amount in enumerate(amounts):
        kind=CLASSES[i%len(CLASSES)]
        due=0 if kind=="redemption" else rng.choice((7,20,30,31,90,180))
        liabilities.append({"obligation_id":oid(i),"class":kind,"amount_cents":amount,
                            "due_day":due,"counterparty_id":identifier(entity,"creditor",i)})
        # Contract cap established in the synthetic opening inventory; later
        # funds/repayments are constrained to it. Cap is not the balance.
        caps[oid(i)]=amount+rng.integer(100_000,5_000_000)
    opening_assets=deepcopy(assets);opening_obligations=deepcopy(liabilities)
    equity_id=identifier(entity,"equity")
    equity=equity_report(assets,liabilities)
    accounts=([{"account_id":a["asset_id"],"type":"asset"} for a in assets]+
              [{"account_id":o["obligation_id"],"type":"liability"} for o in liabilities]+
              [{"account_id":equity_id,"type":"equity"}])
    def line(account, side, amount):
        return {"account_id":account,"side":side,"cents":amount}
    lines=([line(a["asset_id"],"debit",a["book_cents"]) for a in assets]+
           [line(o["obligation_id"],"credit",o["amount_cents"]) for o in liabilities])
    if equity: lines.append(line(equity_id,"credit" if equity>0 else "debit",abs(equity)))
    entries=[{"entry_id":identifier(entity,"journal",0),"sequence":0,"kind":"opening","lines":lines}]
    # Post ordinary funding, settlement and asset transfers. The reserve
    # surplus is conserved by these particular transactions, preserving
    # exact boundary cases; liquidity and composition need not be conserved.
    for seq,kind in enumerate(("funding","repayment","cash_transfer","funding","repayment"),1):
        if kind=="cash_transfer":
            moved=rng.integer(1, min(250_000,assets[0]["book_cents"]-1))
            assets[0]["book_cents"]-=moved; assets[1]["book_cents"]+=moved
            lines=[line(aid(1),"debit",moved),line(aid(0),"credit",moved)]
        else:
            idx=rng.below(len(liabilities)); o=liabilities[idx]
            if kind=="funding":
                amount=rng.integer(1,min(50_000,caps[o["obligation_id"]]-o["amount_cents"]))
                assets[0]["book_cents"]+=amount;o["amount_cents"]+=amount
                lines=[line(aid(0),"debit",amount),line(o["obligation_id"],"credit",amount)]
            else:
                amount=rng.integer(1,min(50_000,o["amount_cents"]-1,assets[0]["book_cents"]-1))
                assets[0]["book_cents"]-=amount;o["amount_cents"]-=amount
                lines=[line(o["obligation_id"],"debit",amount),line(aid(0),"credit",amount)]
        entries.append({"entry_id":identifier(entity,"journal",seq),"sequence":seq,"kind":kind,"lines":lines})
    truth={"context":ctx,"accounts":accounts,"entries":entries,
           "opening_assets":opening_assets,"opening_obligations":opening_obligations,
           "assets":assets,"obligations":liabilities,"contract_caps_cents":caps,
           "closing_equity_cents":equity,"target_design":target,
           "metrics":snapshot_totals(assets,liabilities)}
    return truth


def issuer_view(truth, seed, stratum, family):
    assets=deepcopy(truth["assets"]);obs=deepcopy(truth["obligations"])
    ctx=deepcopy(truth["context"])
    rng=Stream("development",seed,stratum,"perturbation")
    if family=="omit_obligation":
        obs.pop(rng.below(len(obs)))
    elif family=="understate_obligation":
        row=obs[rng.below(len(obs))]
        row["amount_cents"]-=max(1,row["amount_cents"]//2)
    elif family=="negative_obligation":
        row=obs[rng.below(len(obs))]
        row["amount_cents"]=-row["amount_cents"]
    elif family=="duplicate_asset":
        # Same economic asset identity, distinct row; do not invent a second holding.
        assets.append(deepcopy(assets[rng.below(len(assets))]))
    elif family=="conceal_encumbrance":
        row=next(a for a in assets if a["encumbered_cents"]>0)
        row["encumbered_cents"]=0
    elif family=="inflate_asset":
        row=next(a for a in assets if a["kind"]=="treasury")
        row["book_cents"]+=max(1,row["book_cents"]//3)
    elif family=="stale_epoch": ctx["epoch"]-=1
    elif family=="wrong_entity": ctx["entity_id"]=identifier(ctx["entity_id"],"other")
    elif family=="wrong_policy": ctx["policy_id"]="atlas-unapproved-policy"
    elif family!="clean": raise ValueError("unknown family")
    return {"context":ctx,"assets":assets,"obligations":obs,
            "reported_equity_cents":equity_report(assets,obs)}


def independent_view(truth, issuer, seed, stratum, regime):
    rng=Stream("development",seed,stratum,"capture")
    expected=truth["context"]
    population=[{"obligation_id":o["obligation_id"],
                 "cap_cents":truth["contract_caps_cents"][o["obligation_id"]]}
                for o in truth["obligations"]]
    observations=deepcopy(truth["obligations"])
    assets=deepcopy(truth["assets"])
    # Same base capture draw for every regime. Trusted source can have
    # a bounded but not fully observed population. A registry cap is
    # an assumed independent contractual limit (not truth supplied to solver).
    partial=bool(rng.below(2)); omitted_idx=rng.below(len(observations))
    if partial: observations.pop(omitted_idx)
    registry={"source_id":"synthetic-contract-registry","context":deepcopy(expected),
              "available":True,"declares_complete_population":True,
              "entries":population,"observations":observations}
    custody={"source_id":"synthetic-custodian","context":deepcopy(expected),
             "available":True,"declares_complete_population":True,
             "assets":assets}
    mode="none"
    if regime=="missing":
        mode="registry_outage"
        registry.update(available=False,declares_complete_population=False,entries=[],observations=[])
        # Custody left available to isolate scope uncertainty versus absence of all evidence.
    elif regime=="corrupt":
        corrupt=Stream("development",seed,stratum,"source-corruption")
        mode=corrupt.choice(("omitted_registry_id","alter_observed_amount","concealed_encumbrance",
                             "issuer_aligned_population"))
        if mode=="omitted_registry_id":
            bad=population.pop(corrupt.below(len(population)))["obligation_id"]
            registry["observations"]=[o for o in observations if o["obligation_id"]!=bad]
        elif mode=="alter_observed_amount":
            o=observations[corrupt.below(len(observations))]
            o["amount_cents"]=max(1,o["amount_cents"]//2)
        elif mode=="concealed_encumbrance":
            next(a for a in assets if a["encumbered_cents"]>0)["encumbered_cents"]=0
        else: # explicitly modeled collusion, not independent truth
            # Registry omits an actual obligation and observes the remaining population.
            # When issuer omits a liability, align with that omission; otherwise
            # choose an actual liability to omit. Avoid copying negative values.
            ids={o["obligation_id"] for o in issuer["obligations"]}
            absent=[o["obligation_id"] for o in truth["obligations"] if o["obligation_id"] not in ids]
            bad=absent[0] if absent else population[0]["obligation_id"]
            if not absent: mode="omitted_registry_id"
            registry["entries"]=[r for r in population if r["obligation_id"]!=bad]
            registry["observations"]=[deepcopy(o) for o in truth["obligations"] if o["obligation_id"]!=bad]
    elif regime!="trusted": raise ValueError("unknown regime")
    return {"registry":registry,"custody":custody},mode


def make_pair(seed: int, stratum: str, family: str | None = None):
    if type(seed) is not int or seed<0 or stratum not in STRATA:
        raise ValueError("invalid development seed/stratum")
    chosen=family or Stream("development",seed,stratum,"family").choice(FAMILIES[stratum])
    if chosen not in FAMILIES[stratum]: raise ValueError("family outside stratum")
    truth=opening_and_journal(seed,stratum)
    issuer=issuer_view(truth,seed,stratum,chosen)
    pair_id=identifier("development",seed,stratum,"pair")
    for regime in REGIMES:
        independent,mode=independent_view(truth,issuer,seed,stratum,regime)
        case_id=identifier(pair_id,regime)
        public={"schema":SCHEMA,"case_id":case_id,
                "expected_context":deepcopy(truth["context"]),
                "issuer":deepcopy(issuer),"independent":independent}
        # Exact oracle/reference integrity indicators independent of verifier identity.
        # Keep both economic truth and source fidelity for later claim-specific evaluation.
        oracle={"schema":SCHEMA,"case_id":case_id,"partition":"development",
                "cluster_seed":seed,"pair_id":pair_id,"stratum":stratum,"family":chosen,
                "regime":regime,"source_corruption":mode,
                "truth":deepcopy(truth),
                "issuer_reference_consistent":issuer=={
                    "context":truth["context"],"assets":truth["assets"],
                    "obligations":truth["obligations"],
                    "reported_equity_cents":truth["closing_equity_cents"]},
                "input_digest":digest(public)}
        yield public,oracle


def cases(seed_count: int):
    if type(seed_count) is not int or not 1 <= seed_count <= 10_000:
        raise ValueError("seed count must be in 1..10000")
    # No pilot/confirmatory generation permitted in v0.1. No random global state.
    for seed in range(seed_count):
        for stratum in STRATA:
            yield from make_pair(seed,stratum)
