"""M9 source-limited retrospective; distinguish observed counts from scenarios."""
from fractions import Fraction as F
from pathlib import Path
import json
from .clearing import clear
from atlas_bench.model import digest

def retrospective(qa):
    # Source counts previously validated in M1; this recomputes aggregate sums,
    # not a new chain query or raw event validation.
    dates=qa["ethereum"];counts={}
    for day,rec in sorted(dates.items()):
        if not isinstance(rec["counts"],dict) or sum(rec["counts"].values())!=rec["exact_events"]:
            raise ValueError("M1 daily count mismatch")
        counts[day]=rec["counts"]
    totals={}
    for item in counts.values():
        for key,v in item.items():totals[key]=totals.get(key,0)+v
    if totals!=qa["ethereum_summary"]["event_counts"]:raise ValueError("aggregate mismatch")
    return {"source":"M1 QA stored aggregate counts; raw historical payloads not reprocessed",
            "source_digest":digest(qa),"window_utc":"2023-03-06 through 2023-03-17",
            "daily_counts":counts,"total":totals,"event_count":sum(totals.values()),
            "note":"Counts of ERC-20 events are not monetary amounts, unique users, fiat settlements or causal effects."}

def linked_scenarios():
    # Invented stylized USD billion units (not calibrated exposures).
    # SVB Node 0 owes outside 10 and USDC 3.3 in LINK case; in no-link
    # reassign the same 3.3 to outside, keeping total SVB obligations.
    # USDC owes DAI illustrative 2 and outside 38; DAI owes outside 5.
    # These are not actual balance sheets, PSM inventory or legal creditor claims.
    rows=[]
    for linked in (False,True):
        for impact in (F(0),F(1,4),F(1,2),F(1)):
            w=[[0,F(33,10) if linked else 0,0],[0,0,2 if linked else 0],[0,0,0]]
            outside=[10 if linked else F(133,10),38 if linked else 40,5]
            x=[F(133,10)*(1-impact),F(367,10) if linked else 40,3 if linked else 5]
            result=clear(w,outside,x)
            rows.append({"coupled_scenario":linked,"hypothetical_svb_asset_impairment":str(impact),
                         "outside_shortfall_billion_model_units":str(result["outside_shortfall"]),
                         "payments":[str(p) for p in result["payments"]]})
    return rows
