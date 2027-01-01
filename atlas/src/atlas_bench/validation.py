"""Independent benchmark validation: replay, semantic checks, pairing, and hashes.

This validates fixture construction, not the prospective financial verifier.
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
from itertools import zip_longest
import hashlib
import json
from pathlib import Path

from . import SCHEMA, VERSION
from .model import (BPS, CLASSES, FAMILIES, MAX_CENTS, REGIMES, STRATA,
                    canonical, digest, identifier)


def check(condition, why):
    if not condition:
        raise ValueError(why)


def integer(v, lo=0, hi=MAX_CENTS):
    return type(v) is int and lo<=v<=hi


def file_hash(path: Path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024), b""):h.update(chunk)
    return h.hexdigest()


def exact_fields(obj, fields, label):
    check(isinstance(obj,dict) and set(obj)==set(fields),f"{label}: schema or label leakage")


ASSET_FIELDS={"asset_id","kind","book_cents","encumbered_cents","haircut_bps","eligible","available_day"}
OBLIGATION_FIELDS={"obligation_id","class","amount_cents","due_day","counterparty_id"}
CONTEXT_FIELDS={"entity_id","epoch","currency","unit","liability_classes","valuation_basis",
                "rounding","horizon_days","policy_id"}


def by_id(rows, key):
    result={}
    for row in rows:
        ident=row[key]
        check(isinstance(ident,str) and ident and ident not in result, f"duplicate/invalid {key}")
        result[ident]=row
    return result


def replay(truth):
    """Compute balances from posting lines independently of generator amounts."""
    accounts=by_id(truth["accounts"],"account_id")
    check(all(a["type"] in ("asset","liability","equity") for a in accounts.values()),"account type")
    eq=[k for k,v in accounts.items() if v["type"]=="equity"]
    check(len(eq)==1,"expected one equity account")
    balances={k:0 for k in accounts}
    entries=truth["entries"]
    check(len(entries)>=2 and entries[0]["kind"]=="opening","opening entry")
    by_id(entries,"entry_id")
    posting_count=0
    def compare_assets_obligations(assets, obs):
        a=by_id(assets,"asset_id"); o=by_id(obs,"obligation_id")
        check(set(a).isdisjoint(o) and set(a)|set(o)|set(eq)==set(accounts),"account population")
        check(all(accounts[k]["type"]=="asset" and balances[k]==v["book_cents"] for k,v in a.items()),"asset replay mismatch")
        check(all(accounts[k]["type"]=="liability" and balances[k]==-v["amount_cents"] for k,v in o.items()),"liability replay mismatch")
    for seq,entry in enumerate(entries):
        check(type(entry["sequence"]) is int and entry["sequence"]==seq,"sequence mismatch")
        check(len(entry["lines"])>=2,"one-sided journal")
        check(seq==0 or entry["kind"] in ("funding","repayment","cash_transfer"),"event kind")
        if seq:
            check(len(entry["lines"])==2,"event must have two postings")
            # One debit and one equal credit with the modeled account types.
            roles={(accounts[line["account_id"]]["type"],line["side"]) for line in entry["lines"]}
            expected={
                "funding":{("asset","debit"),("liability","credit")},
                "repayment":{("liability","debit"),("asset","credit")},
                "cash_transfer":{("asset","debit"),("asset","credit")},
            }[entry["kind"]]
            check(roles==expected and len({line["account_id"] for line in entry["lines"]})==2,"event posting roles")
            cash_ids={a["asset_id"] for a in truth["opening_assets"] if a["kind"]=="cash"}
            check(all(line["account_id"] in cash_ids for line in entry["lines"]
                      if accounts[line["account_id"]]["type"]=="asset"),"event must use cash")
        delta=0
        for line in entry["lines"]:
            k=line["account_id"];v=line["cents"]
            check(k in accounts and line["side"] in ("debit","credit") and integer(v,1),"invalid posting")
            signed=v if line["side"]=="debit" else -v
            delta+=signed;balances[k]+=signed;posting_count+=1
        check(delta==0,"unbalanced journal transaction")
        check(sum(balances.values())==0,"unbalanced cumulative ledger")
        check(all(balances[k]>=0 if v["type"]=="asset" else balances[k]<=0
                  for k,v in accounts.items() if v["type"]!="equity"),"negative asset/liability balance")
        if seq==0:compare_assets_obligations(truth["opening_assets"],truth["opening_obligations"])
        for k,cap in truth["contract_caps_cents"].items():
            check(-balances[k]<=cap,"contract cap exceeded during journal replay")
    compare_assets_obligations(truth["assets"],truth["obligations"])
    check(-balances[eq[0]]==truth["closing_equity_cents"],"equity replay mismatch")
    return len(entries),posting_count


def metrics(truth):
    """Independent Fraction-based reference arithmetic, including flooring."""
    assets=truth["assets"]; obs=truth["obligations"]
    a=by_id(assets,"asset_id");o=by_id(obs,"obligation_id")
    reserve=[];liquid=[]
    for row in a.values():
        b,e,h=row["book_cents"],row["encumbered_cents"],row["haircut_bps"]
        check(integer(b,1) and integer(e,0,b) and integer(h,0,BPS),"asset valuation range")
        check(type(row["eligible"]) is bool and integer(row["available_day"],0,3650),"asset metadata")
        q=int(Fraction(b-e)*Fraction(BPS-h,BPS)) if row["eligible"] else 0
        reserve.append(q)
        if row["available_day"]<=truth["context"]["horizon_days"]:liquid.append(q)
    caps=truth["contract_caps_cents"]
    check(set(caps)==set(o),"contract population")
    initial=by_id(truth["opening_obligations"],"obligation_id")
    for k,row in o.items():
        check(row["class"] in CLASSES and integer(row["due_day"],0,3650),"obligation metadata")
        check(integer(row["amount_cents"],1) and integer(caps[k],row["amount_cents"]),"cap/balance range")
        check(caps[k]>initial[k]["amount_cents"],"opening cap invariant")
    A=sum(v["book_cents"] for v in a.values());L=sum(v["amount_cents"] for v in o.values())
    R=sum(reserve);C=sum(liquid)
    D=sum(v["amount_cents"] for v in o.values() if v["due_day"]<=truth["context"]["horizon_days"])
    return {"assets_cents":A,"liabilities_cents":L,"equity_cents":A-L,"reserve_cents":R,
            "reserve_surplus_cents":R-L,"liquid_cents":C,"due_cents":D,
            "liquidity_surplus_cents":C-D,"economic_coverage":R>=L,"liquidity_coverage":C>=D}


def differences(a,b):
    return {k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}


def check_issuer(pub,oracle):
    t=oracle["truth"];iss=pub["issuer"];family=oracle["family"]
    check(set(iss)=={"context","assets","obligations","reported_equity_cents"},"issuer schema")
    check(iss["reported_equity_cents"]==sum(a["book_cents"] for a in iss["assets"])-
          sum(o["amount_cents"] for o in iss["obligations"]),"issuer arithmetic identity")
    a=by_id(t["assets"],"asset_id");o=by_id(t["obligations"],"obligation_id")
    # Except the deliberate duplicate, issuer identifiers must be unique.
    if family=="duplicate_asset":
        check(len(iss["assets"])==len(a)+1,"duplicate cardinality")
        counts=Counter(x["asset_id"] for x in iss["assets"])
        check(set(counts)==set(a) and list(counts.values()).count(2)==1 and
              all(v in (1,2) for v in counts.values()),"duplicate identity")
        check(all(x==a[x["asset_id"]] for x in iss["assets"]),"duplicate record content")
        ai=a
    else: ai=by_id(iss["assets"],"asset_id")
    oi=by_id(iss["obligations"],"obligation_id")
    cd=differences(iss["context"],t["context"])
    ad=differences(ai,a);od=differences(oi,o)
    if family=="clean":
        check(not(cd or ad or od),"dirty clean control")
    elif family=="omit_obligation":
        check(not(cd or ad) and len(od)==1 and set(oi)<set(o),"liability omission")
    elif family in ("understate_obligation","negative_obligation"):
        check(not(cd or ad) and len(od)==1 and set(oi)==set(o),"obligation mutation scope")
        k=next(iter(od))
        check(differences(oi[k],o[k])=={"amount_cents"},"amount-only mutation")
        old,new=o[k]["amount_cents"],oi[k]["amount_cents"]
        check(new<old and (new>0 if family=="understate_obligation" else new==-old),"amount mutation direction")
    elif family in ("conceal_encumbrance","inflate_asset"):
        check(not(cd or od) and len(ad)==1 and set(ai)==set(a),"asset mutation scope")
        k=next(iter(ad)); field="encumbered_cents" if family=="conceal_encumbrance" else "book_cents"
        check(differences(ai[k],a[k])=={field},"asset field mutation")
        check(ai[k][field]==0<a[k][field] if field=="encumbered_cents" else ai[k][field]>a[k][field],
              "asset mutation direction")
    elif family=="duplicate_asset":check(not(cd or od),"duplicate mutation scope")
    elif family in ("stale_epoch","wrong_entity","wrong_policy"):
        field={"stale_epoch":"epoch","wrong_entity":"entity_id","wrong_policy":"policy_id"}[family]
        check(not(ad or od) and cd=={field},"context-only mutation")
        if family=="stale_epoch":check(iss["context"][field]<t["context"][field],"stale epoch")
    else:raise ValueError("unknown issuer family")
    expected_consistent=family=="clean"
    check(oracle["issuer_reference_consistent"] is expected_consistent,"issuer fidelity label")


def check_sources(pub,oracle):
    """Validate soundness of finite bounds only under the trusted design regime."""
    t=oracle["truth"]; reg=pub["independent"]["registry"];cust=pub["independent"]["custody"]
    check(reg["source_id"]!=cust["source_id"],"source separation")
    check(reg["context"]==cust["context"]==t["context"],"source context")
    caps=by_id(reg["entries"],"obligation_id"); obs=by_id(reg["observations"],"obligation_id")
    ca=by_id(cust["assets"],"asset_id")
    real_o=by_id(t["obligations"],"obligation_id"); real_a=by_id(t["assets"],"asset_id")
    check(set(obs)<=set(caps)<=set(real_o),"unexpected obligation identities")
    check(set(ca)==set(real_a),"custody identity population")
    check(all(integer(row["cap_cents"],1) for row in caps.values()),"registry cap type/range")
    check(all(integer(row["amount_cents"],1,caps[k]["cap_cents"]) for k,row in obs.items()),"observed amount outside cap")
    for k,row in caps.items():check(row["cap_cents"]==t["contract_caps_cents"][k],"unexpected cap change")
    if oracle["regime"]=="trusted":
        check(reg["available"] is True and reg["declares_complete_population"] is True and
              cust["available"] is True and cust["declares_complete_population"] is True,"trusted source declaration")
        check(set(caps)==set(real_o) and all(obs[k]==real_o[k] for k in obs) and ca==real_a,
              "trusted source differs from reference")
        lo=sum(o["amount_cents"] for o in obs.values())
        u=sum(caps[k]["cap_cents"] for k in caps.keys()-obs.keys())
        L=sum(o["amount_cents"] for o in real_o.values())
        check(lo<=L<=lo+u,"trusted finite bound unsound")
        check(oracle["source_corruption"]=="none","unexpected corruption label")
        return "bounded_partial" if u else "complete"
    if oracle["regime"]=="missing":
        check(reg["available"] is False and reg["declares_complete_population"] is False and
              not caps and not obs and ca==real_a and oracle["source_corruption"]=="registry_outage",
              "missing source not modeled correctly")
        return "unbounded"
    check(reg["available"] is True and reg["declares_complete_population"] is True,"corrupt declaration")
    mode=oracle["source_corruption"]
    if mode in ("omitted_registry_id","issuer_aligned_population"):
        if mode=="issuer_aligned_population":
            omitted=set(real_o)-set(caps)
            check(omitted.isdisjoint({o["obligation_id"] for o in pub["issuer"]["obligations"]}),
                  "collusion label without aligned issuer omission")
        check(len(set(real_o)-set(caps))==1 and ca==real_a and all(obs[k]==real_o[k] for k in obs),
              "registry omission mismatch")
    elif mode=="alter_observed_amount":
        changed=[k for k,row in obs.items() if row!=real_o[k]]
        check(set(caps)==set(real_o) and len(changed)==1 and ca==real_a,"corrupt balance mismatch")
        k=changed[0]
        check(differences(obs[k],real_o[k])=={"amount_cents"} and obs[k]["amount_cents"]<real_o[k]["amount_cents"],
              "corrupt balance direction")
    elif mode=="concealed_encumbrance":
        changed=[k for k,row in ca.items() if row!=real_a[k]]
        check(set(caps)==set(real_o) and len(changed)==1 and all(obs[k]==real_o[k] for k in obs),
              "custody corruption")
        k=changed[0]
        check(differences(ca[k],real_a[k])=={"encumbered_cents"} and
              ca[k]["encumbered_cents"]==0<real_a[k]["encumbered_cents"],"concealed encumbrance")
    else:raise ValueError("unknown corruption")
    return "untrusted" # even if declared complete, never a soundness guarantee


def validate_case(pub,oracle,*,allow_pilot=False):
    check(set(pub)=={"schema","case_id","expected_context","issuer","independent"},"public schema/label leak")
    check(set(pub["independent"])=={"registry","custody"},"independent schema/label leak")
    check(pub["schema"]==oracle["schema"]==SCHEMA and pub["case_id"]==oracle["case_id"],"case/schema mismatch")
    check(digest(pub)==oracle["input_digest"],"input digest mismatch")
    t=oracle["truth"];check(pub["expected_context"]==t["context"],"reference context mismatch")
    # Strict nested public schemas prevent accidental publication of oracle metadata.
    for c in (pub["expected_context"],pub["issuer"]["context"],
              pub["independent"]["registry"]["context"],pub["independent"]["custody"]["context"]):
        exact_fields(c,CONTEXT_FIELDS,"context")
    reg=pub["independent"]["registry"];cust=pub["independent"]["custody"]
    exact_fields(reg,{"source_id","context","available","declares_complete_population","entries","observations"},"registry")
    exact_fields(cust,{"source_id","context","available","declares_complete_population","assets"},"custody")
    for row in reg["entries"]:exact_fields(row,{"obligation_id","cap_cents"},"registry entry")
    for row in [*reg["observations"],*pub["issuer"]["obligations"]]:
        exact_fields(row,OBLIGATION_FIELDS,"obligation")
    for row in [*cust["assets"],*pub["issuer"]["assets"]]:
        exact_fields(row,ASSET_FIELDS,"asset")
    check(t["context"]["currency"]=="USD" and t["context"]["unit"]=="cent" and
          t["context"]["liability_classes"]==list(CLASSES) and t["context"]["horizon_days"]==30,
          "scope definition")
    check((oracle["partition"]=="development" or (allow_pilot is True and oracle["partition"]=="pilot")) and oracle["stratum"] in STRATA and
          oracle["family"] in FAMILIES[oracle["stratum"]] and oracle["regime"] in REGIMES,
          "invalid partition/label")
    seed=oracle["cluster_seed"]
    check(integer(seed,2**256,2**257-1) if oracle["partition"]=="pilot" else integer(seed,0,9999),"seed domain")
    pair=identifier("development",seed,oracle["stratum"],"pair")
    check(oracle["pair_id"]==pair and pub["case_id"]==identifier(pair,oracle["regime"]),"case/pair identity")
    counts=replay(t);m=metrics(t)
    check(m==t["metrics"] and m["assets_cents"]==m["liabilities_cents"]+t["closing_equity_cents"],
          "reference metric mismatch")
    s=m["reserve_surplus_cents"]
    design=t["target_design"]
    check({"positive":s>1,"negative":s< -1,"equal":s==0,"one_above":s==1,"one_below":s==-1}.get(design,False),
          "boundary design mismatch")
    check_issuer(pub,oracle);status=check_sources(pub,oracle)
    return counts,m,status


def json_lines(path):
    with path.open("rb") as f:
        for row in f:
            obj=json.loads(row)
            check(row==canonical(obj)+b"\n","noncanonical or incomplete JSONL line")
            yield obj


def validate_bundle(directory: Path):
    """Validate the actual generated files, not generator output in memory."""
    p=Path(directory)
    raw=(p/"manifest.json").read_bytes();manifest=json.loads(raw)
    check(raw==canonical(manifest)+b"\n","noncanonical manifest")
    check(manifest["strata"]==list(STRATA) and manifest["regimes"]==list(REGIMES),"manifest design")
    check(manifest["source_provenance"]=="procedural synthetic; no source datasets or external calibration","manifest provenance")
    check(manifest["schema"]==SCHEMA and manifest["generator_version"]==VERSION and
          manifest["partition"]=="development","manifest version/partition")
    n=manifest["seed_count"];check(integer(n,1,10000),"manifest seed count")
    check(set(manifest["files"])=={"inputs.jsonl","oracle.jsonl"},"manifest files")
    for fname,desc in manifest["files"].items():
        path=p/fname
        check(path.stat().st_size==desc["bytes"] and file_hash(path)==desc["sha256"],"file digest/size mismatch: "+fname)
    totals=Counter();families=Counter();strata=Counter();regimes=Counter();capture=Counter()
    corruption=Counter();designs=Counter();pair_digests={};pairs=Counter();seen=set();entities={};record_owners={}
    for pub,oracle in zip_longest(json_lines(p/"inputs.jsonl"),json_lines(p/"oracle.jsonl")):
        check(pub is not None and oracle is not None,"file length mismatch")
        check(pub["case_id"] not in seen,"duplicate case id");seen.add(pub["case_id"])
        seed=oracle["cluster_seed"];check(seed<n,"seed outside manifest")
        (entries,postings),m,status=validate_case(pub,oracle)
        pair=(seed,oracle["stratum"]);signature=digest([oracle["truth"],pub["issuer"],oracle["family"]])
        if pair in pair_digests:check(pair_digests[pair]==signature,"paired truth or issuer changed across regimes")
        else:
            pair_digests[pair]=signature; totals["independent_ledger_truths"]+=1
            totals["journal_entries_unique"]+=entries;totals["postings_unique"]+=postings
            totals["asset_records_unique"]+=len(oracle["truth"]["assets"])
            totals["obligation_records_unique"]+=len(oracle["truth"]["obligations"])
            for row in oracle["truth"]["assets"]+oracle["truth"]["obligations"]:
                rid=row.get("asset_id") or row["obligation_id"]
                check(rid not in record_owners,"record identity reused across independent pairs")
                record_owners[rid]=pair
            designs[oracle["truth"]["target_design"]]+=1
            totals["economic_favorable_truths"]+=m["economic_coverage"]
            totals["liquidity_favorable_truths"]+=m["liquidity_coverage"]
            totals["positive_equity_but_reserve_shortfall"]+=m["equity_cents"]>0 and not m["economic_coverage"]
        ent=oracle["truth"]["context"]["entity_id"]
        check(ent not in entities or entities[ent]==pair,"entity reused across independent pairs")
        entities[ent]=pair;pairs[(seed,oracle["stratum"],oracle["regime"])]+=1
        totals["cases"]+=1;families[oracle["family"]]+=1;strata[oracle["stratum"]]+=1
        regimes[oracle["regime"]]+=1;capture[status]+=1;corruption[oracle["source_corruption"]]+=1
    expected={(s,t,r) for s in range(n) for t in STRATA for r in REGIMES}
    check(set(pairs)==expected and all(v==1 for v in pairs.values()),"missing or duplicate design cell")
    check(totals["cases"]==manifest["case_count"]==n*len(STRATA)*len(REGIMES),"case count")
    return {"status":"pass","schema":SCHEMA,"generator_version":VERSION,
            "independent_seed_clusters":n,"totals":dict(totals),"families":dict(families),
            "strata":dict(strata),"regimes":dict(regimes),"capture_states":dict(capture),
            "source_corruptions":dict(corruption),"truth_designs_by_unique_ledger":dict(designs),
            "file_digests_verified":True,"semantic_validation":"independent replay and Fraction reference",
            "not_evidence_of":"verifier accuracy, crypto soundness, actual solvency, or real-world fraud frequency"}
