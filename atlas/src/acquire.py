"""Acquire the frozen public ATLAS windows. No credentials or paid services.
Third-party payloads remain in an external data directory, never in Git.
"""
from __future__ import annotations
import argparse, concurrent.futures as cf, csv, datetime as dt, hashlib, http.cookiejar
import io, json, os, pathlib, time, urllib.parse as up, urllib.request as ur, zipfile
import xml.etree.ElementTree as ET
from lxml import html

UA = "ATLAS academic research data acquisition"
BASE = pathlib.Path(os.environ.get("ATLAS_DATA", "atlas-data")).resolve()
QUARTERS = [f"{y}{q}" for y in range(2019, 2025) for q in ("0331", "0630", "0930", "1231")]
DAYS = [(dt.date(2023,3,6)+dt.timedelta(days=i)).isoformat() for i in range(12)]
TABLES = ("blocks","logs","token_transfers","transactions")

def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def atomic_json(path, payload):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+".tmp")
    tmp.write_text(json.dumps(payload,indent=2,sort_keys=True)+"\n")
    tmp.replace(path)

def sha_file(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024), b""): h.update(chunk)
    return h.hexdigest()

def request(url, data=None, headers=None, opener=None):
    h={"User-Agent":UA, **(headers or {})}
    req=ur.Request(url, data=data, headers=h)
    return (opener.open if opener else ur.urlopen)(req,timeout=90)

def read_json(url):
    with request(url) as r: return json.load(r)

def record(path, url, extra=None):
    result={"path":str(path.relative_to(BASE)),"source":url,"bytes":path.stat().st_size,
            "sha256":sha_file(path),"retrieved_utc":utc(),**(extra or {})}
    atomic_json(path.with_suffix(path.suffix+".manifest.json"),result)
    print("OK",result["path"],result["bytes"],flush=True)
    return result

def valid_cached(p):
    m=p.with_suffix(p.suffix+".manifest.json")
    if p.is_file() and m.is_file():
        j=json.loads(m.read_text())
        if j["bytes"]==p.stat().st_size and sha_file(p)==j["sha256"]: return j
    return None

def download(rel,url,expected=None):
    p=BASE/rel; p.parent.mkdir(parents=True,exist_ok=True)
    cached=valid_cached(p)
    if cached and (expected is None or cached["bytes"]==expected): return cached
    tmp=p.with_suffix(p.suffix+".part")
    # Large immutable public S3 files use resumable ranges. All bytes are acquired.
    if expected is not None and expected>32*1024*1024:
        chunk=32*1024*1024
        if tmp.exists() and tmp.stat().st_size>expected: tmp.unlink()
        while (start:=tmp.stat().st_size if tmp.exists() else 0)<expected:
            end=min(start+chunk,expected)-1
            for i in range(4):
                try:
                    with request(url,headers={"Range":f"bytes={start}-{end}"}) as r:
                        if r.status!=206 or not r.headers.get("Content-Range","").startswith(f"bytes {start}-{end}/"):
                            raise IOError("unexpected range response")
                        b=r.read(end-start+2)
                        if len(b)!=end-start+1: raise IOError("short range")
                    with tmp.open("ab") as f: f.write(b)
                    break
                except Exception:
                    if i==3: raise
                    time.sleep(2**i)
        if tmp.stat().st_size!=expected: raise IOError("object size")
    else:
        for i in range(4):
            try:
                with request(url) as r,tmp.open("wb") as f:
                    for chunk in iter(lambda:r.read(1024*1024),b""): f.write(chunk)
                if expected is not None and tmp.stat().st_size!=expected:raise IOError("object size")
                break
            except Exception:
                if i==3:raise
                time.sleep(2**i)
    tmp.replace(p);return record(p,url)

def _ffiec_once(q):
    p=BASE/"raw/ffiec"/f"{q}.zip";p.parent.mkdir(parents=True,exist_ok=True)
    if (c:=valid_cached(p)):return c
    url="https://cdr.ffiec.gov/public/pws/downloadbulkdata.aspx"
    op=ur.build_opener(ur.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    prefix="ctl00$MainContentHolder$"
    def req(d=None):
        return request(url, up.urlencode(d).encode() if d else None, {"Referer":url,"Content-Type":"application/x-www-form-urlencoded"},op)
    def root(d=None):
        with req(d) as r:return html.fromstring(r.read())
    def fields(r):return {n.get("name"):n.get("value","") for n in r.xpath('//input[@type="hidden"]') if n.get("name")}
    a=fields(root());a.update({"__EVENTTARGET":prefix+"ListBox1","__EVENTARGUMENT":"","ctl00$MainContentHolder$ListBox1":"ReportingSeriesSinglePeriod",prefix+"FormatType":"TSVRadioButton"})
    b=root(a); date=dt.datetime.strptime(q,"%Y%m%d").strftime("%m/%d/%Y")
    val=next(n.get("value") for n in b.xpath('//select[@id="DatesDropDownList"]/option') if n.text_content().strip()==date)
    a=fields(b);a.update({"__EVENTTARGET":"","__EVENTARGUMENT":"",prefix+"ListBox1":"ReportingSeriesSinglePeriod",prefix+"DatesDropDownList":val,prefix+"FormatType":"TSVRadioButton",prefix+"TabStrip1$Download_0":"Download"})
    tmp=p.with_suffix(".zip.part")
    with req(a) as r,tmp.open("wb") as f:
        for buf in iter(lambda:r.read(1024*1024),b""):f.write(buf)
    with zipfile.ZipFile(tmp) as z:
        if z.testzip():raise ValueError("bad ZIP")
        members=len(z.namelist())
    tmp.replace(p);return record(p,url,{"quarter":q,"members":members})

def ffiec(q):
    for i in range(4):
        try:return _ffiec_once(q)
        except Exception:
            if i==3:raise
            time.sleep(3*2**i)

def fdic(q):
    p=BASE/"raw/fdic"/f"{q}.json";p.parent.mkdir(parents=True,exist_ok=True)
    if (c:=valid_cached(p)):return c
    base="https://api.fdic.gov/banks/financials"
    args={"filters":"REPDTE:"+q,"fields":"CERT,REPDTE,NAME,ASSET,DEP,LIAB,EQ","limit":1000,"sort_by":"CERT","sort_order":"ASC"}
    records=[];total=None;urls=[]
    for off in range(0,100000,1000):
        args["offset"]=off;url=base+"?"+up.urlencode(args);urls.append(url);j=read_json(url)
        n=j["meta"]["total"]
        if total is None:total=n
        elif total!=n:raise ValueError("pagination total changed")
        records.extend(r["data"] for r in j["data"])
        if len(records)>=total:break
        if not j["data"]:raise ValueError("short pagination")
    if len(records)!=total or len({(r["CERT"],r["REPDTE"]) for r in records})!=total:raise ValueError("FDIC incomplete or duplicate keys")
    atomic_json(p,{"total":total,"records":records})
    return record(p,base,{"quarter":q,"rows":total,"requests":urls})

def ethereum_list(table,day):
    base="https://aws-public-blockchain.s3.amazonaws.com/"
    ns={"s":"http://s3.amazonaws.com/doc/2006-03-01/"}
    prefix=f"v1.0/eth/{table}/date={day}/";key=None;items=[]
    while True:
        args={"list-type":"2","prefix":prefix,"max-keys":"1000"}
        if key:args["continuation-token"]=key
        with request(base+"?"+up.urlencode(args)) as r:root=ET.fromstring(r.read())
        items.extend({"key":x.findtext("s:Key",namespaces=ns),"size":int(x.findtext("s:Size",namespaces=ns)),"etag":x.findtext("s:ETag",namespaces=ns)} for x in root.findall("s:Contents",ns))
        if root.findtext("s:IsTruncated",namespaces=ns)!="true":break
        key=root.findtext("s:NextContinuationToken",namespaces=ns)
    items=[x for x in items if x["key"].endswith(".parquet")]
    if not items:raise ValueError("missing partition")
    return items

def ethereum_catalog():
    with cf.ThreadPoolExecutor(max_workers=6) as ex:
        groups=list(ex.map(lambda x:ethereum_list(*x),[(t,d) for t in TABLES for d in DAYS]))
    items=[x for g in groups for x in g]
    atomic_json(BASE/"catalog/ethereum.json",items)
    print("ETH catalog",len(items),"objects",sum(x["size"] for x in items),"bytes",flush=True)
    return items

def ethereum_fetch(item):
    key=item["key"];return download("raw/ethereum/"+key.removeprefix("v1.0/eth/"),"https://aws-public-blockchain.s3.amazonaws.com/"+up.quote(key,safe="/="),item["size"])

SMALL={
 "raw/treasury/yield-curve-rates-1990-2024.csv":"https://home.treasury.gov/system/files/276/yield-curve-rates-1990-2024.csv",
 "raw/sec/svbfg-companyfacts.json":"https://data.sec.gov/api/xbrl/companyfacts/CIK0000719739.json",
 "raw/coinmetrics/usdc.csv":"https://raw.githubusercontent.com/coinmetrics/data/master/csv/usdc.csv",
 "raw/coinmetrics/dai.csv":"https://raw.githubusercontent.com/coinmetrics/data/master/csv/dai.csv",
 "raw/coinmetrics/LICENSE.txt":"https://raw.githubusercontent.com/coinmetrics/data/master/LICENSE",
 "raw/circle/feb2023.pdf":"https://6778953.fs1.hubspotusercontent-na1.net/hubfs/6778953/USDCAttestationReports/2023%20USDC_Circle%20Examination%20Report%20February%202023.pdf",
 "raw/circle/mar2023.pdf":"https://6778953.fs1.hubspotusercontent-na1.net/hubfs/6778953/USDCAttestationReports/2023/2023%20USDC_Circle%20Examination%20Report%20March%202023.pdf",
 "raw/circle/mar2023-announcement.html":"https://www.circle.com/pressroom/3-3-billion-of-usdc-reserve-risk-removed-dollar-de-peg-closes",
 "raw/fed/svb-review.html":"https://www.federalreserve.gov/publications/2023-april-svb-executive-summary.htm",
 "raw/fed/stablecoins-2024.html":"https://www.federalreserve.gov/econres/notes/feds-notes/primary-and-secondary-markets-for-stablecoins-20240223.html",
 "raw/fed/stablecoins-2025.html":"https://www.federalreserve.gov/econres/notes/feds-notes/in-the-shadow-of-bank-run-lessons-from-the-silicon-valley-bank-failure-and-its-impact-on-stablecoins-20251217.html",
 "raw/sky/psm.md":"https://raw.githubusercontent.com/sky-ecosystem/governance-manual/main/module-index/module-psm.md",
 "raw/aws/license.txt":"https://raw.githubusercontent.com/aws-samples/digital-assets-examples/main/LICENSE",
 "raw/ethereum-etl/README.md":"https://raw.githubusercontent.com/blockchain-etl/ethereum-etl/develop/README.md",
 "raw/ethereum-etl/LICENSE":"https://raw.githubusercontent.com/blockchain-etl/ethereum-etl/develop/LICENSE"
}

def run(tasks,workers):
    errors=[]
    with cf.ThreadPoolExecutor(max_workers=workers) as ex:
        futures={ex.submit(fn,*args):label for label,fn,args in tasks}
        for f in cf.as_completed(futures):
            try:f.result()
            except Exception as e:
                errors.append({"task":futures[f],"error":f"{type(e).__name__}: {e}"})
                print("ERROR",errors[-1],flush=True)
    return errors

def main():
    ap=argparse.ArgumentParser();ap.add_argument("group",choices=["small","bank","ethereum","catalog","all"]);ap.add_argument("--workers",type=int,default=4);args=ap.parse_args()
    tasks=[]
    if args.group in ("small","all"):tasks.extend((k,download,(k,v)) for k,v in SMALL.items())
    if args.group in ("bank","all"):
        tasks.extend(("ffiec:"+q,ffiec,(q,)) for q in QUARTERS)
        tasks.extend(("fdic:"+q,fdic,(q,)) for q in QUARTERS)
    if args.group in ("ethereum","catalog","all"):
        items=ethereum_catalog()
        if args.group!="catalog": tasks.extend((x["key"],ethereum_fetch,(x,)) for x in items)
    errors=run(tasks,args.workers)
    atomic_json(BASE/f"reports/acquire-{args.group}.json",{"completed_utc":utc(),"tasks":len(tasks),"errors":errors})
    if errors:raise SystemExit(1)

if __name__=="__main__":main()
