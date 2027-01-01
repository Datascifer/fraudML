"""Retrieve retained DOI metadata for screening; no copyright abstracts distributed."""
import csv,concurrent.futures, pathlib,json, urllib.request,urllib.parse
from lxml import html
INPUT=pathlib.Path(__file__).resolve().parents[1]/"research/screening.csv"
def fetch(row):
    doi=row["doi"]
    try:
        with urllib.request.urlopen(urllib.request.Request("https://api.crossref.org/works/"+urllib.parse.quote(doi,safe="/"),headers={"User-Agent":"ATLAS academic evidence review"}),timeout=25) as r:
            m=json.load(r)["message"]
        abstract=m.get("abstract","")
        return {"doi":doi,"title":row["title"],"type":m.get("type"),"abstract_available":bool(abstract),"abstract":html.fromstring(abstract).text_content() if abstract else "", "url":m.get("URL"),"error":None}
    except Exception as e:
        return {"doi":doi,"title":row["title"],"error":str(e),"abstract_available":False}
if __name__=="__main__":
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument("private_output",type=pathlib.Path);args=ap.parse_args()
    with INPUT.open() as f: rows=[r for r in csv.DictReader(f) if r["decision"]=="retain_for_fulltext"]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e: results=list(e.map(fetch,rows))
    args.private_output.write_text(json.dumps(results,indent=2))
    print("records",len(results),"abstracts",sum(r["abstract_available"] for r in results),"errors",sum(bool(r["error"]) for r in results))
