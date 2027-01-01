"""Repeat bounded bibliographic retrieval. Store metadata, no copyrighted full text."""
import urllib.request, urllib.parse, json, datetime, pathlib, csv, time
import concurrent.futures as cf
Q={
 "S1":"proof of solvency cryptographic proof liabilities distributed auditing",
 "S2":"zero knowledge proof financial accounting liabilities reconciliation collateral",
 "S3":"privacy preserving financial network analytics secure multiparty computation systemic risk stress testing",
 "S4":"financial contagion clearing liquidity interbank network reconstruction",
 "S5":"stablecoin reserves backing financial stability bank runs USDC Dai",
 "S6":"verifiable computation financial stress testing attestation transparency evidence",
}
ROOT=pathlib.Path(__file__).resolve().parents[1]/"research"
ROOT.mkdir(exist_ok=True)
CUTOFF="2026-12-31"
def probe(item):
 key,query=item
 url="https://api.crossref.org/works?"+urllib.parse.urlencode({"query.bibliographic":query,"filter":"until-pub-date:"+CUTOFF,"rows":20,"select":"DOI,title,author,published,type,URL,container-title"})
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"ATLAS research literature review"}),timeout=40) as r:j=json.load(r)["message"]
  rows=[]
  for i,x in enumerate(j["items"],1):
   rows.append({"query_id":key,"rank":i,"doi":x.get("DOI","").lower(),"title":(x.get("title") or [""])[0],"year":x.get("published",{}).get("date-parts",[[None]])[0][0],"authors":"; ".join((a.get("family") or a.get("name") or "") for a in x.get("author",[])[:8]),"venue":(x.get("container-title") or [""])[0],"type":x.get("type",""),"url":x.get("URL","")})
  return {"query_id":key,"query":query,"url":url,"total_reported":j["total-results"],"retrieved":len(rows),"rows":rows}
 except Exception as e:return {"query_id":key,"query":query,"url":url,"error":str(e),"rows":[]}
with cf.ThreadPoolExecutor(max_workers=3) as ex:results=list(ex.map(probe,Q.items()))
rows=[row for r in results for row in r["rows"]]
with (ROOT/"crossref_hits.csv").open("w",newline="") as f:
 w=csv.DictWriter(f,fieldnames=["query_id","rank","doi","title","year","authors","venue","type","url"]);w.writeheader();w.writerows(rows)
(ROOT/"search_log.json").write_text(json.dumps({"cutoff":CUTOFF,"retrieved_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"searches":[{k:v for k,v in r.items() if k!="rows"} for r in results],"record_count":len(rows),"unique_doi_count":len({r["doi"] for r in rows if r["doi"]})},indent=2)+"\n")
for r in results:
 print(r["query_id"],r.get("retrieved"),r.get("error",""))
 for a in r["rows"]:print(f"{a['rank']:02} {a['title'][:115]} | {a['doi']}")
