"""Optional noncommercial research-only Coin Metrics market context sidecar.

No restricted values are included in the primary M2 benchmark. Reads local
CSV snapshots and creates two labeled model scenarios per observed daily row.
Never writes within a Git checkout. No downloading, trading, or forecasting.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal, InvalidOperation, localcontext
from fractions import Fraction
import json
from pathlib import Path
import shutil
import tempfile

from .model import BPS, Stream, canonical, identifier
from .validation import file_hash, check

START=date(2019,1,1)
END=date(2024,12,31)
EVENT_START=date(2023,3,6)
EVENT_END=date(2023,3,17)
ASSETS=("USDC","DAI")
SCENARIOS=("observed","synthetic_stress","synthetic_normalization")
FIELDS=("observation_id","parent_id","asset","date_utc","period","scenario",
        "is_synthetic","price_usd","supply_native_units","price_shock_bps",
        "supply_shock_bps","peg_weight_bps","source","source_sha256")
LICENSE="CC BY-NC 4.0"
LICENSE_URL="https://creativecommons.org/licenses/by-nc/4.0/"


def period(d):
    if d<EVENT_START:return "pre_event"
    if d<=EVENT_END:return "event"
    return "post_event"


def decimal_value(v):
    if not v:return None
    try:
        x=Decimal(v)
        return x if x.is_finite() and x>0 else None
    except InvalidOperation:return None


def load_observed(root):
    """Fixed M1 event context plus broad retrospective 2019–2024 window."""
    license_path=root/"LICENSE.txt"
    check("Attribution-NonCommercial 4.0" in license_path.read_text(),"Coin Metrics license missing or changed")
    out={};stats={};sources={}
    for asset in ASSETS:
        p=root/(asset.lower()+".csv");sha=file_hash(p)
        sources[p.name]={"sha256":sha,"bytes":p.stat().st_size,
                         "url":"https://raw.githubusercontent.com/coinmetrics/data/master/csv/"+p.name}
        counts=Counter();seen=set();dates=[]
        with p.open(encoding="utf-8",newline="") as f:
            reader=csv.DictReader(f)
            check({"time","PriceUSD","SplyCur"}<=set(reader.fieldnames or []),"source schema")
            for r in reader:
                counts["all_source_rows"]+=1
                d=date.fromisoformat(r["time"][:10])
                if not START<=d<=END:continue
                counts["window_rows"]+=1
                check(d not in seen,"duplicate source date")
                seen.add(d)
                price=decimal_value(r["PriceUSD"]);supply=decimal_value(r["SplyCur"])
                if price is None or supply is None:
                    counts["excluded_missing_or_nonpositive"]+=1;continue
                dates.append(d);counts["observed_rows"]+=1
                parent=identifier("coinmetrics-market-blend-v1",sha,asset,d.isoformat())
                out[parent]={"observation_id":identifier(parent,"observed"),"parent_id":parent,
                             "asset":asset,"date_utc":d.isoformat(),"period":period(d),
                             "scenario":"observed","is_synthetic":"0",
                             "price_usd":str(price),"supply_native_units":str(supply),
                             "price_shock_bps":"0","supply_shock_bps":"0","peg_weight_bps":"0",
                             "source":"Coin Metrics Community Data","source_sha256":sha}
        counts["calendar_days"]=(END-START).days+1
        counts["dates_without_row"]=counts["calendar_days"]-len(seen)
        stats[asset]={**counts,"first_valid_date":min(dates).isoformat() if dates else None,
                      "last_valid_date":max(dates).isoformat() if dates else None}
    sources["LICENSE.txt"]={"sha256":file_hash(license_path),"bytes":license_path.stat().st_size,
                            "url":"https://raw.githubusercontent.com/coinmetrics/data/master/LICENSE"}
    return out,stats,sources


def synthetic_rows(row):
    # Explicit assumptions, deliberately not fitted to empirical returns.
    # Stress: 0.5–5% downward price shock, 1–15% supply contraction.
    # Normalization: partial move toward USD 1 and 0–3% supply expansion.
    rng=Stream("market-blend-v1",row["asset"],row["date_utc"])
    for scenario in SCENARIOS[1:]:
        with localcontext() as ctx:
            ctx.prec=80
            price=Decimal(row["price_usd"]);supply=Decimal(row["supply_native_units"])
            if scenario=="synthetic_stress":
                pshock=-rng.integer(50,500);sshock=-rng.integer(100,1500);weight=0
                price=price*(Decimal(BPS+pshock)/BPS)
            else:
                pshock=0;sshock=rng.integer(0,300);weight=rng.integer(1000,9000)
                price=price+(Decimal(1)-price)*(Decimal(weight)/BPS)
            supply=supply*(Decimal(BPS+sshock)/BPS)
        yield {**row,"observation_id":identifier(row["parent_id"],scenario),
               "scenario":scenario,"is_synthetic":"1",
               "price_usd":str(price),"supply_native_units":str(supply),
               "price_shock_bps":str(pshock),"supply_shock_bps":str(sshock),
               "peg_weight_bps":str(weight)}


def validate_market(root,output):
    """Check exact original rows, rational scenario arithmetic and group ratios."""
    real,source_stats,sources=load_observed(root)
    p=output/"market_blend.csv"
    grouped=defaultdict(dict);counts=Counter();by_period=defaultdict(Counter);by_asset=defaultdict(Counter)
    ids=set()
    with p.open(encoding="utf-8",newline="") as f:
        reader=csv.DictReader(f)
        check(tuple(reader.fieldnames or ())==FIELDS,"blend schema")
        for row in reader:
            parent=row["parent_id"];scenario=row["scenario"]
            check(parent in real and scenario in SCENARIOS,"unrecognized parent/scenario")
            check(row["observation_id"] not in ids and scenario not in grouped[parent],"duplicate row or scenario")
            check(row["observation_id"]==identifier(parent,scenario),"row identity")
            ids.add(row["observation_id"]);grouped[parent][scenario]=row
            observed=real[parent]
            if scenario=="observed":check(row==observed,"observed row differs from source")
            else:
                for k in ("parent_id","asset","date_utc","period","source","source_sha256"):
                    check(row[k]==observed[k],"synthetic parent provenance mismatch")
                check(row["is_synthetic"]=="1","synthetic label")
                price=Fraction(Decimal(observed["price_usd"]));supply=Fraction(Decimal(observed["supply_native_units"]))
                pshock=int(row["price_shock_bps"]);sshock=int(row["supply_shock_bps"]);w=int(row["peg_weight_bps"])
                if scenario=="synthetic_stress":
                    check(-500<=pshock<=-50 and -1500<=sshock<=-100 and w==0,"stress parameters")
                    expected_price=price*Fraction(BPS+pshock,BPS)
                else:
                    check(pshock==0 and 0<=sshock<=300 and 1000<=w<=9000,"normalization parameters")
                    expected_price=price+(1-price)*Fraction(w,BPS)
                check(Fraction(Decimal(row["price_usd"]))==expected_price,"synthetic price")
                check(Fraction(Decimal(row["supply_native_units"]))==supply*Fraction(BPS+sshock,BPS),"synthetic supply")
            counts[scenario]+=1;by_period[row["period"]][scenario]+=1;by_asset[row["asset"]][scenario]+=1
    check(set(grouped)==set(real) and all(set(g)==set(SCENARIOS) for g in grouped.values()),"parent coverage or ratio")
    check(counts["observed"]>0 and all(counts[s]==counts["observed"] for s in SCENARIOS),"1:2 ratio")
    return {"status":"pass","license":LICENSE,"license_url":LICENSE_URL,
            "scope":"market context only; noncommercial research; not ledger truth or forecast",
            "source_files":sources,"source_stats":source_stats,"window":[START.isoformat(),END.isoformat()],
            "event_window":[EVENT_START.isoformat(),EVENT_END.isoformat()],"counts_by_scenario":dict(counts),
            "counts_by_period":{k:dict(v) for k,v in by_period.items()},
            "counts_by_asset":{k:dict(v) for k,v in by_asset.items()},
            "observed":counts["observed"],"synthetic":counts["synthetic_stress"]+counts["synthetic_normalization"],
            "total":sum(counts.values()),"every_parent_has_two_simulated_rows":True,
            "output":{"sha256":file_hash(p),"bytes":p.stat().st_size}}


def ensure_outside_git(p):
    p=p.resolve()
    check(not any((parent/".git").exists() for parent in (p,*p.parents)),
          "restricted dataset must be outside any Git checkout")


def generate_market(root,output,research_only=False):
    check(research_only is True,"explicit noncommercial research acknowledgement required")
    root=root.resolve();output=output.resolve();ensure_outside_git(output);ensure_outside_git(root)
    if output.exists():raise FileExistsError(output)
    output.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix=".atlas-nc-market-",dir=output.parent))
    try:
        rows,_,_=load_observed(root)
        with (tmp/"market_blend.csv").open("w",encoding="utf-8",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=FIELDS,lineterminator="\n")
            writer.writeheader()
            for row in sorted(rows.values(),key=lambda r:(r["date_utc"],r["asset"])):
                writer.writerow(row);writer.writerows(synthetic_rows(row))
        report=validate_market(root,tmp)
        (tmp/"validation.json").write_bytes(canonical(report)+b"\n")
        (tmp/"NOTICE.txt").write_text(
            "Coin Metrics Community Data (https://github.com/coinmetrics/data), CC BY-NC 4.0, "
            "https://creativecommons.org/licenses/by-nc/4.0/.\n"
            "Observed rows selected from PriceUSD and SplyCur; two modeled modifications per source row. "
            "Derived research dataset, no endorsement, noncommercial use only. "
            "Do not publish or combine with commercial product workflows without rights review.\n")
        tmp.rename(output)
        return report
    except BaseException:
        shutil.rmtree(tmp,ignore_errors=True);raise


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source",required=True,type=Path)
    ap.add_argument("--output",required=True,type=Path)
    ap.add_argument("--research-only",action="store_true")
    ap.add_argument("--validate",action="store_true")
    a=ap.parse_args()
    check(a.research_only,"research-only acknowledgement required")
    ensure_outside_git(a.source);ensure_outside_git(a.output)
    result=validate_market(a.source,a.output) if a.validate else generate_market(a.source,a.output,a.research_only)
    print(json.dumps(result,indent=2,sort_keys=True))


if __name__=="__main__":main()
