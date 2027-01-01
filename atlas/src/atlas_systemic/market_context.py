"""Noncommercial M9 market context, never write source or derived rows in Git."""
from pathlib import Path
from decimal import Decimal,localcontext
import argparse,json,hashlib
from atlas_bench.market_blend import load_observed,ensure_outside_git
from atlas_bench.model import canonical

def analyze(source,output,source_manifest,research_only=False):
    if research_only is not True:raise ValueError("explicit research-only acknowledgement required")
    source=source.resolve();output=output.resolve()
    ensure_outside_git(source);ensure_outside_git(output)
    if output.exists():raise FileExistsError(output)
    rows,stats,files=load_observed(source)
    expected=json.loads(source_manifest.read_text())
    if any(expected[n]["sha256"]!=v["sha256"] for n,v in files.items()):
        raise ValueError("source snapshot differs from M1/M2")
    out={}
    with localcontext() as ctx:
        ctx.prec=80
        for asset in ("USDC","DAI"):
            event=sorted((r for r in rows.values() if r["asset"]==asset and r["period"]=="event"),key=lambda r:r["date_utc"])
            if len(event)!=12 or len({r["date_utc"] for r in event})!=12:raise ValueError("event coverage")
            minimum=min(event,key=lambda r:Decimal(r["price_usd"]))
            first,last=map(lambda r:Decimal(r["supply_native_units"]),(event[0],event[-1]))
            out[asset]={"rows":len(event),"minimum_daily_price_usd":minimum["price_usd"],
                        "minimum_date_utc":minimum["date_utc"],"first_supply":str(first),
                        "last_supply":str(last),"supply_change_pct":str(100*(last-first)/first)}
    result={"attribution":"Coin Metrics Community Data, CC BY-NC 4.0 https://creativecommons.org/licenses/by-nc/4.0/",
            "selection":"observed daily PriceUSD/SplyCur only (no synthetic rows); 2023-03-06 to 2023-03-17 UTC",
            "statistics":out,"warning":"daily observations, not intraday lows, reserve ownership or causal estimates"}
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open("xb") as f:f.write(canonical(result)+b"\n")
    return {"rows":{k:v["rows"] for k,v in out.items()},"source_hashes_match":True,
            "private_output_sha256":hashlib.sha256(output.read_bytes()).hexdigest(),"license":"CC BY-NC 4.0",
            "restricted_values_committed":False}
if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source",type=Path,required=True);ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--source-manifest",type=Path,required=True);ap.add_argument("--research-only",action="store_true")
    a=ap.parse_args();print(json.dumps(analyze(a.source,a.output,a.source_manifest,a.research_only),sort_keys=True,indent=2))
