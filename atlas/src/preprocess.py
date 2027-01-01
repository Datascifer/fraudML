"""ATLAS public-source QA and scoped preprocessing. Outputs stay outside Git.
Exact ERC-20 amounts are decoded from log data, never reconstructed from floats.
"""
from __future__ import annotations
import argparse, csv, datetime as dt, hashlib, io, json, pathlib, re, zipfile
from collections import Counter
from decimal import Decimal
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from pypdf import PdfReader
from acquire import BASE, QUARTERS, DAYS, SMALL, atomic_json, sha_file

TOKENS = {"0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48": ("USDC",6),
          "0x6b175474e89094c44da98b954eedeac495271d0f": ("DAI",18)}
ZERO="0x"+"0"*40
TRANSFER="0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
def check(v,msg):
    if not v: raise ValueError(msg)
def load(p): return json.loads(p.read_text())
def num(v):
    if v is None or str(v).strip()=="": return None
    return int(v)
def tsv(z,n):
    with z.open(n) as f:
        yield from csv.reader(io.TextIOWrapper(f,encoding="latin1",newline=""),delimiter="\t")
def write_rows(p,rows):
    if not rows: return
    p.parent.mkdir(parents=True,exist_ok=True)
    pq.write_table(pa.Table.from_pylist(rows),p,compression="zstd")
def bank(root,out):
    summary={}; fd_all=[]; ff_all=[]
    for q in QUARTERS:
        a=root/"fdic"/(q+".json");b=root/"ffiec"/(q+".zip")
        if not a.exists() or not b.exists(): summary[q]={"status":"missing"};continue
        j=load(a); fd=j["records"];check(j["total"]==len(fd),"FDIC count")
        check(len({(r["CERT"],r["REPDTE"]) for r in fd})==len(fd),"FDIC unique")
        check(all(r["REPDTE"]==q for r in fd),"FDIC period")
        fd_rows=[{"cert":r["CERT"],"period":q,"name":r["NAME"],"assets_kusd":num(r.get("ASSET")),"liabilities_kusd":num(r.get("LIAB")),"equity_kusd":num(r.get("EQ")),"deposits_kusd":num(r.get("DEP"))} for r in fd]
        with zipfile.ZipFile(b) as z:
            check(z.testzip() is None,"FFIEC CRC")
            por=next(n for n in z.namelist() if "Bulk POR " in n)
            rc=next(n for n in z.namelist() if re.search(r"Schedule RC \d+\.txt$",n))
            it=tsv(z,por);header=next(it);rows=[dict(zip(header,r)) for r in it if r]
            pmap={r["IDRSSD"]:r for r in rows}
            check(len(pmap)==len(rows),"POR duplicate")
            it=tsv(z,rc);h=next(it);desc=dict(zip(h,next(it)))
            for code,meaning in (("2170","TOTAL ASSETS"),("2948","TOTAL LIABILITIES"),("G105","TOT EQT CAP INC NONCTRL MINORITY INT"),("2200","TOTAL DEPOSITS")):
                check(any(meaning in desc.get(p+code,"") for p in ("RCFD","RCON","RCFN")),"unexpected field "+code)
            ff=[];seen=set()
            for row in it:
                if not row:continue
                r=dict(zip(h,row));rid=r["IDRSSD"]
                check(rid not in seen,"RC duplicate");seen.add(rid)
                # RCFD consolidated column where present; otherwise domestic-only filer RCON.
                scope="RCFD" if num(r.get("RCFD2170")) is not None else "RCON"
                get=lambda c:num(r.get(scope+c))
                domestic=num(r.get("RCON2200"));foreign=num(r.get("RCFN2200"))
                total=domestic+foreign if domestic is not None and foreign is not None else (domestic if scope=="RCON" else None)
                meta=pmap.get(rid,{})
                ff.append({"idrssd":int(rid),"cert":num(meta.get("FDIC Certificate Number")),"period":q,
                    "scope":scope,"filing_type":meta.get("Financial Institution Filing Type"),
                    "last_submission":meta.get("Last Date/Time Submission Updated On"),
                    "assets_kusd":get("2170"),"liabilities_kusd":get("2948"),
                    "equity_total_kusd":get("G105"),"equity_bank_kusd":get("3210"),
                    "deposits_domestic_kusd":domestic,"deposits_foreign_kusd":foreign,"deposits_total_kusd":total})
        def identity(rows,a,l,e):
            vals=[r[a]-r[l]-r[e] for r in rows if all(r[x] is not None for x in (a,l,e))]
            return {"checked":len(vals),"exact":sum(v==0 for v in vals),"nonzero":sum(v!=0 for v in vals),"max_abs_kusd":max(map(abs,vals),default=None)}
        certs={r["cert"] for r in ff if r["cert"] not in (None,0)}
        fd_certs={r["cert"] for r in fd_rows}
        summary[q]={"status":"parsed","fdic_rows":len(fd_rows),"ffiec_por_rows":len(rows),"ffiec_rc_rows":len(ff),
                    "rc_missing_por":len(seen-set(pmap)),"por_missing_rc":len(set(pmap)-seen),
                    "common_cert":len(certs&fd_certs),"fdic_only_certs":len(fd_certs-certs),"ffiec_only_certs":len(certs-fd_certs),
                    "fdic_identity":identity(fd_rows,"assets_kusd","liabilities_kusd","equity_kusd"),
                    "ffiec_identity":identity(ff,"assets_kusd","liabilities_kusd","equity_total_kusd"),
                    "ffiec_scope":dict(Counter(r["scope"] for r in ff)),
                    "ffiec_missing":{k:sum(r[k] is None for r in ff) for k in ("assets_kusd","liabilities_kusd","equity_total_kusd","deposits_total_kusd")}}
        fd_all+=fd_rows;ff_all+=ff
    write_rows(out/"bank/fdic.parquet",fd_all);write_rows(out/"bank/ffiec.parquet",ff_all)
    a={(r["cert"],r["period"]):r for r in fd_all}; b={(r["cert"],r["period"]):r for r in ff_all if r["cert"] not in (None,0)}
    check(len(a)==len(fd_all),"FDIC duplicate across panel")
    check(len(b)==sum(r["cert"] not in (None,0) for r in ff_all),"FFIEC duplicate CERT by period")
    keys=a.keys()&b.keys()
    cs={}
    for x,y in (("assets_kusd","assets_kusd"),("liabilities_kusd","liabilities_kusd"),("equity_kusd","equity_bank_kusd"),("equity_kusd","equity_total_kusd")):
        diffs=[a[k][x]-b[k][y] for k in keys if a[k][x] is not None and b[k][y] is not None]
        cs[x+"__"+y]={"compared":len(diffs),"exact":sum(v==0 for v in diffs),"within_1_kusd":sum(abs(v)<=1 for v in diffs),"max_abs_kusd":max(map(abs,diffs),default=None)}
    return {"quarters":summary,"fdic_total":len(fd_all),"ffiec_total":len(ff_all),"cross_source":{"matched":len(keys),"fdic_only":len(a.keys()-b.keys()),"ffiec_only":len(b.keys()-a.keys()),"comparisons":cs}}
def price_supply(root,out):
    report={};prices=[]
    for symbol in ("usdc","dai"):
        r=list(csv.DictReader((root/"coinmetrics"/(symbol+".csv")).open()))
        sel=[{"source":"coinmetrics","symbol":symbol.upper(),"date":x["time"][:10],"price_usd":x.get("PriceUSD") or None,"supply":x.get("SplyCur") or None,"ethereum_supply":None}
             for x in r if x["time"][:10] in DAYS]
        check(len(sel)==len(DAYS) and len({x["date"] for x in sel})==len(DAYS),"CM event coverage")
        for x in sel:
            for k in ("price_usd","supply"):
                if x[k] is not None:check(Decimal(x[k]).is_finite() and Decimal(x[k])>=0,"CM invalid value")
        prices+=sel;report["coinmetrics_"+symbol]={"source_rows":len(r),"event_rows":len(sel),"missing_price":sum(not x["price_usd"] for x in sel),"missing_supply":sum(not x["supply"] for x in sel)}
    write_rows(out/"stablecoins/daily.parquet",prices)
    return report
def treasury(root,out):
    rows=[]
    for x in csv.DictReader((root/"treasury/yield-curve-rates-1990-2024.csv").open()):
        date=dt.datetime.strptime(x["Date"],"%m/%d/%y").date()
        if 2019<=date.year<=2024:
            rows.append({"date":date.isoformat(),"three_month_pct":x["3 Mo"] or None,"ten_year_pct":x["10 Yr"] or None})
    check(len({r["date"] for r in rows})==len(rows),"Treasury duplicate")
    write_rows(out/"treasury/daily.parquet",rows)
    return {"rows":len(rows),"missing_3m":sum(r["three_month_pct"] is None for r in rows),"missing_10y":sum(r["ten_year_pct"] is None for r in rows)}
def disclosures(root,out):
    j=load(root/"sec/svbfg-companyfacts.json")
    rows=[]
    for k in ("Assets","Liabilities","StockholdersEquity","StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"):
        vals=[r for r in j["facts"]["us-gaap"][k]["units"]["USD"] if r.get("end")=="2022-12-31" and r.get("filed","9999")<"2023-03-10"]
        check(len(vals)==1,"SEC accession ambiguous "+k)
        rows.append({"concept":k,**vals[0]})
    write_rows(out/"disclosures/svbfg.parquet",rows)
    reports={}
    for f in sorted((root/"circle").glob("*.pdf")):
        reader=PdfReader(f)
        text="\n".join(page.extract_text() or "" for page in reader.pages)
        p=out/"disclosures"/(f.stem+".txt");p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text)
        check("USDC" in text and "accountant" in text.lower(),"Circle PDF text missing")
        reports[f.name]={"pages":len(reader.pages),"extracted_chars":len(text),"scope":"point-in-time reserve exam, not audit of all company liabilities"}
    return {"sec_concepts":len(rows),"sec_balance_with_nci":rows[0]["val"]-rows[1]["val"]-rows[3]["val"],"circle":reports}

def canonical_address(value):
    """Normalize 20-byte address or zero-padded ABI word; reject other encodings."""
    if not isinstance(value,str):raise ValueError("invalid address")
    v=value.lower()
    if re.fullmatch(r"0x[0-9a-f]{40}",v):return v
    if re.fullmatch(r"0x0{24}[0-9a-f]{40}",v):return "0x"+v[-40:]
    raise ValueError("invalid address or nonzero ABI padding")

def decode_transfer(r):
    topics=r.get("topics") or []
    if not topics or topics[0].lower()!=TRANSFER:return None
    check(len(topics)==3,"unexpected ERC20 transfer topics")
    def address(t):
        check(re.fullmatch(r"0x[0-9a-fA-F]{64}",t) is not None and t[2:26]=="0"*24,"bad ABI address")
        return canonical_address(t)
    check(re.fullmatch(r"0x[0-9a-fA-F]{64}",r["data"]) is not None,"bad uint256")
    token=r["address"].lower()
    sym,dec=TOKENS[token]
    src,dst=address(topics[1]),address(topics[2])
    return {"symbol":sym,"token_address":token,"decimals":dec,"from_address":src,"to_address":dst,
        "raw_amount":str(int(r["data"],16)),"event_type":"mint" if src==ZERO else ("burn" if dst==ZERO else "transfer"),
        "transaction_hash":r["transaction_hash"],"log_index":r["log_index"],"block_number":r["block_number"],
        "block_hash":r["block_hash"],"block_timestamp":r["block_timestamp"]}
def target_rows(pf,field,values,cols=None):
    for b in pf.iter_batches(columns=cols,batch_size=131072):
        m=pc.is_in(pc.utf8_lower(b.column(b.schema.get_field_index(field))),value_set=pa.array(list(values)))
        yield from pa.Table.from_batches([b]).filter(m).to_pylist()
def event_key(r):return (r["transaction_hash"],r["log_index"])
def address_recheck(pf,event_path):
    rows=pq.read_table(event_path,columns=["transaction_hash","log_index","from_address","to_address"],partitioning=None).to_pylist()
    expected={event_key(r):(r["from_address"],r["to_address"]) for r in rows}
    mismatches={"from_address":0,"to_address":0}
    for r in target_rows(pf,"token_address",TOKENS,["token_address","transaction_hash","log_index","from_address","to_address"]):
        k=event_key(r)
        if k not in expected:continue
        for i,f in enumerate(("from_address","to_address")):
            mismatches[f]+=canonical_address(r[f])!=expected[k][i]
    return mismatches
def eth_day(root,out,day,prior=None):
    tables={}; fingerprints={}
    for t in ("blocks","logs","token_transfers","transactions"):
        files=list((root/"ethereum"/t/("date="+day)).glob("*.parquet"))
        if not files:continue
        check(len(files)==1,"unexpected multipart partition; extend loader")
        tables[t]=pq.ParquetFile(files[0])
        m=files[0].with_suffix(files[0].suffix+".manifest.json")
        fingerprints[t]=load(m)["sha256"] if m.exists() else sha_file(files[0])
    report={"source_fingerprints":fingerprints,"objects":{k:{"rows":v.metadata.num_rows,"schema":str(v.schema_arrow.remove_metadata())} for k,v in tables.items()},"status":"partial"}
    if not all(k in tables for k in ("blocks","logs","token_transfers")):return report
    # Resume transaction corroboration of previously decoded exact event cache.
    event_path=out/"ethereum"/("date="+day)/"erc20_exact.parquet"
    reusable=bool(prior and event_path.exists() and prior.get("event_sha256")==sha_file(event_path)
                  and all(prior.get("source_fingerprints",{}).get(t)==fingerprints.get(t) for t in ("blocks","logs","token_transfers")))
    if reusable and prior.get("status") in ("validated","exceptions") and prior.get("source_fingerprints")==fingerprints:
        return prior
    if reusable and prior.get("status")=="awaiting_transactions" and "transactions" in tables:
        rows=pq.read_table(event_path,columns=["transaction_hash","block_number","block_hash","block_timestamp"],partitioning=None).to_pylist()
        check(len(rows)==prior["exact_events"],"cached exact event row count mismatch")
        tx_expected={}
        for r in rows:
            data=(r["block_number"],r["block_hash"],r["block_timestamp"])
            check(r["transaction_hash"] not in tx_expected or tx_expected[r["transaction_hash"]]==data,"same tx inconsistent block")
            tx_expected[r["transaction_hash"]]=data
        matched=set();tx=tables["transactions"];hashcol="hash" if "hash" in tx.schema_arrow.names else "transaction_hash"
        for r in target_rows(tx,hashcol,tx_expected,[hashcol,"block_number","block_hash","block_timestamp"]):
            h=r[hashcol];check(h not in matched,"duplicate tx");matched.add(h)
            check(tx_expected[h]==(r["block_number"],r["block_hash"],r["block_timestamp"]),"tx/event block or timestamp mismatch")
        mismatch=dict(prior["mismatches"]);mismatch["missing_tx"]=len(set(tx_expected)-matched)
        mismatch.update(address_recheck(tables["token_transfers"],event_path))
        return {**prior,"source_fingerprints":fingerprints,"objects":report["objects"],"mismatches":mismatch,"matched_transactions":len(matched),
                "status":"validated" if not any(mismatch.values()) else "exceptions"}
    b=tables["blocks"].read(columns=["number","hash","parent_hash","timestamp"]).to_pylist(); b.sort(key=lambda x:x["number"])
    check(len({r["number"] for r in b})==len(b),"duplicate blocks")
    check(all(n["number"]==p["number"]+1 and n["parent_hash"]==p["hash"] for p,n in zip(b,b[1:])),"block chain gap")
    check(all(x["timestamp"].date().isoformat()==day for x in b),"block period")
    byblock={r["number"]:r for r in b}
    ev={}
    for r in target_rows(tables["logs"],"address",TOKENS,["address","topics","data","transaction_hash","log_index","block_number","block_hash","block_timestamp"]):
        d=decode_transfer(r)
        if d is None:continue
        key=event_key(d);check(key not in ev,"duplicate log")
        check(d["block_number"] in byblock and d["block_hash"]==byblock[d["block_number"]]["hash"] and d["block_timestamp"]==byblock[d["block_number"]]["timestamp"],"log block mismatch")
        ev[key]=d
    seen=set(); mismatch=Counter(); float_loss=0
    for r in target_rows(tables["token_transfers"],"token_address",TOKENS,["token_address","from_address","to_address","value","transaction_hash","log_index","block_number","block_hash","block_timestamp"]):
        k=event_key(r);check(k not in seen,"transfer duplicate");seen.add(k)
        if k not in ev:mismatch["only_transfer_row"]+=1;continue
        d=ev[k]
        for field in ("token_address","from_address","to_address","block_number","block_hash","block_timestamp"):
            if (canonical_address(r[field]) if field in ("from_address","to_address","token_address") else r[field])!=d[field]: mismatch[field]+=1
        if r["value"] is None or not isinstance(r["value"],(float,int)):mismatch["non_numeric_transfer_value"]+=1
        elif float(int(d["raw_amount"]))!=float(r["value"]):mismatch["double_rounding_mismatch"]+=1
        elif int(r["value"])!=int(d["raw_amount"]):float_loss+=1
    tx_expected={}
    for d in ev.values():
        h=d["transaction_hash"]; data=(d["block_number"],d["block_hash"],d["block_timestamp"])
        check(h not in tx_expected or tx_expected[h]==data,"same tx inconsistent block")
        tx_expected[h]=data
    txids=set(tx_expected);matched=set()
    tx=tables.get("transactions")
    hashcol="hash" if tx is None or "hash" in tx.schema_arrow.names else "transaction_hash"
    if tx is not None:
        cols=[hashcol,"block_number","block_hash","block_timestamp"]
        for r in target_rows(tx,hashcol,txids,cols):
            h=r[hashcol];check(h not in matched,"duplicate transaction");matched.add(h)
            check(tx_expected[h]==(r["block_number"],r["block_hash"],r["block_timestamp"]),"tx/event block or timestamp mismatch")
        mismatch["missing_tx"]=len(txids-matched)
    mismatch["only_log"]=len(set(ev)-seen)
    write_rows(out/"ethereum"/("date="+day)/"erc20_exact.parquet",list(ev.values()))
    counts=Counter((r["symbol"],r["event_type"]) for r in ev.values())
    report.update(event_sha256=sha_file(event_path),status="awaiting_transactions" if tx is None else ("validated" if not any(mismatch.values()) else "exceptions"),first_block=b[0]["number"],last_block=b[-1]["number"],first_parent_hash=b[0]["parent_hash"],last_hash=b[-1]["hash"],exact_events=len(ev),transfer_rows=len(seen),matched_transactions=len(matched),float_precision_loss_rows=float_loss,
        counts={f"{a}_{k}":v for (a,k),v in counts.items()},mismatches=dict(mismatch))
    return report
def ethereum(root,out,report_path,resume=False):
    results={}
    for d in DAYS:
        old=None
        if resume and report_path.exists():
            old=load(report_path).get("ethereum",{}).get(d,{})
        try: results[d]=eth_day(root,out,d,old)
        except Exception as e:results[d]={"status":"error","error":f"{type(e).__name__}: {e}"}
        print(d,results[d].get("status"),results[d].get("exact_events"),flush=True)
    return results
def inventory(base):
    root=base/"raw"; expected=set(SMALL)
    expected.update(f"raw/ffiec/{q}.zip" for q in QUARTERS)
    expected.update(f"raw/fdic/{q}.json" for q in QUARTERS)
    cat=base/"catalog/ethereum.json"
    if cat.exists():expected.update("raw/ethereum/"+x["key"].removeprefix("v1.0/eth/") for x in load(cat))
    verified=[];missing=[];bad=[]
    for rel in sorted(expected):
        f=base/rel;m=f.with_suffix(f.suffix+".manifest.json")
        if not f.exists() or not m.exists():missing.append(rel);continue
        j=load(m)
        if j["bytes"]!=f.stat().st_size or j["sha256"]!=sha_file(f):bad.append(rel);continue
        verified.append(j)
    return {"expected":len(expected),"verified":len(verified),"bytes":sum(x["bytes"] for x in verified),"missing":missing,"bad":bad,"manifests":verified}
def main():
    ap=argparse.ArgumentParser();ap.add_argument("group",choices=["small","bank","ethereum","inventory","all"]);ap.add_argument("--data",type=pathlib.Path,default=BASE);ap.add_argument("--resume",action="store_true");args=ap.parse_args()
    base=args.data.resolve();root=base/"raw";out=base/"processed";qa=base/"reports/qa.json"
    report=load(qa) if qa.exists() else {}
    if args.group in ("small","all"):
        report.update(treasury=treasury(root,out),markets=price_supply(root,out),disclosures=disclosures(root,out))
    if args.group in ("bank","all"):report["bank"]=bank(root,out)
    if args.group in ("ethereum","all"):
        report["ethereum"]=ethereum(root,out,qa,args.resume)
        checks=[]
        for d1,d2 in zip(DAYS,DAYS[1:]):
            a,b=report["ethereum"][d1],report["ethereum"][d2]
            if "last_block" in a and "first_block" in b:
                checks.append({"days":[d1,d2],"consecutive":a["last_block"]+1==b["first_block"] and a["last_hash"]==b["first_parent_hash"]})
        report["ethereum_cross_day"]=checks
    if args.group in ("inventory","all"):report["inventory"]=inventory(base)
    atomic_json(qa,report)
if __name__=="__main__":main()
