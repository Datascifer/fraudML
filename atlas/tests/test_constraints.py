"""M3 mathematical, schema, trust-boundary and independent-reference tests."""
from copy import deepcopy
from fractions import Fraction
from itertools import product
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))

from atlas_bench.generator import make_pair
from atlas_bench.model import context
from atlas_constraints.engine import (
    ADVERSE, FAVORABLE, INSUFFICIENT, MAX_TOTAL, MAX_CENTS, MAX_RECORDS,
    Admission, Bound, compare, evaluate_evidence, evaluate_issuer, asset,
)
from atlas_constraints.qa import from_generator
from atlas_constraints.__main__ import strict_json


CTX = context("test-entity")
TRUST = Admission(True, True)


def holding(k="a", b=100, e=0, h=0, eligible=True, day=0):
    return {"asset_id":k,"kind":"treasury","book_cents":b,"encumbered_cents":e,
            "haircut_bps":h,"eligible":eligible,"available_day":day}


def debt(k="l", n=100, d=0):
    return {"obligation_id":k,"class":"term_funding","amount_cents":n,
            "due_day":d,"counterparty_id":"creditor"}


def fixture(assets=None, debts=None, *, caps=None, ac=True, lc=True):
    if assets is None: assets=[holding()]
    if debts is None: debts=[debt()]
    if caps is None: caps=[dict(obligation_id=o["obligation_id"],cap_cents=o["amount_cents"]) for o in debts]
    return {"custody":{"source_id":"synthetic-custodian","context":deepcopy(CTX),
                       "available":True,"declares_complete_population":ac,"assets":assets},
            "registry":{"source_id":"synthetic-contract-registry","context":deepcopy(CTX),
                        "available":True,"declares_complete_population":lc,
                        "entries":caps,"observations":debts}}


def calc(obj, admission=TRUST):
    return evaluate_evidence(obj, CTX, admission=admission)


def predicate(result, key="reserve_coverage"):
    return result["comparisons"][key]


class ConstraintTests(unittest.TestCase):
    def test_exhaustive_finite_rectangles(self):
        boxes = [Bound(a,b) for a in range(6) for b in range(a,6)]
        for a,l in product(boxes, repeat=2):
            possible=[x-y for x in range(a.lower,a.upper+1) for y in range(l.lower,l.upper+1)]
            c=compare(a,l)
            self.assertEqual((c.surplus_lower,c.surplus_upper),(min(possible),max(possible)))
            expected=FAVORABLE if all(v>=0 for v in possible) else ADVERSE if all(v<0 for v in possible) else INSUFFICIENT
            self.assertEqual(c.state,expected)

    def test_unbounded_directional_sign(self):
        self.assertEqual(compare(Bound(100,None),Bound(0,100)).state,FAVORABLE)
        self.assertEqual(compare(Bound(0,99),Bound(100,None)).state,ADVERSE)
        self.assertEqual(compare(Bound(100,100),Bound(0,None)).state,INSUFFICIENT)
        self.assertEqual(compare(Bound(0,None),Bound(0,None)).state,INSUFFICIENT)
        self.assertIsNone(compare(Bound(0,0),Bound(0,None)).surplus_lower)
        self.assertIsNone(compare(Bound(0,None),Bound(0,0)).surplus_upper)

    def test_zero_and_penny_boundaries(self):
        for cents,expected in [(0,ADVERSE),(99,ADVERSE),(100,FAVORABLE),(101,FAVORABLE)]:
            self.assertEqual(predicate(calc(fixture([holding(b=cents)])))["state"],expected)
        self.assertEqual(predicate(calc(fixture([],[])))["state"],FAVORABLE)
        self.assertEqual(predicate(calc(fixture([],[],lc=False)))["state"],INSUFFICIENT)

    def test_rational_floor_and_monotonicity(self):
        for b,e,h in product(range(11),range(11),[0,1,4999,5000,9999,10000]):
            if e>b: continue
            q=asset(holding(b=b,e=e,h=h)).reserve
            self.assertEqual(q,int(Fraction(b-e)*Fraction(10000-h,10000)))
            self.assertLessEqual(q,b)
            if e<b:self.assertLessEqual(asset(holding(b=b,e=e+1,h=h)).reserve,q)
            if h<10000:self.assertLessEqual(asset(holding(b=b,e=e,h=h+1)).reserve,q)
        self.assertEqual(asset(holding(b=MAX_CENTS,h=1)).reserve, MAX_CENTS*9999//10000)
        self.assertEqual(asset(holding(b=100,eligible=False)).reserve,0)
        r=calc(fixture([holding("x",b=1,h=5000),holding("y",b=1,h=5000)],[]))
        self.assertEqual(predicate(r)["resources"]["lower"],0) # floor per holding

    def test_large_exact_total(self):
        rows=[holding("a"+str(i),b=MAX_CENTS) for i in range(MAX_RECORDS)]
        r=calc(fixture(rows,[]))
        self.assertEqual(predicate(r)["resources"]["lower"],MAX_TOTAL)
        self.assertGreater(MAX_TOTAL,2**63-1)
        with self.assertRaises(ValueError):
            calc(fixture(rows+[holding("extra")],[]))

    def test_invalid_bound(self):
        for x in [(True,1),(-1,0),(1,0),(0,1.5),(0,MAX_TOTAL+1),(0,float("inf"))]:
            with self.assertRaises(ValueError): Bound(*x)

    def test_book_reserve_liquidity_separate(self):
        r=calc(fixture([holding(b=150,e=60)], [debt(n=100)]))
        self.assertEqual(predicate(r,"book_equity")["state"],FAVORABLE)
        self.assertEqual(predicate(r)["state"],ADVERSE)
        self.assertEqual(predicate(r,"horizon_liquidity")["state"],ADVERSE)

    def test_prefix_shortfall_despite_terminal_coverage(self):
        r=calc(fixture([holding(b=100,day=2)],[debt(n=100,d=0)]))
        self.assertEqual(predicate(r,"horizon_liquidity")["state"],FAVORABLE)
        self.assertEqual(r["prefix_liquidity"]["state"],ADVERSE)
        self.assertEqual(r["prefix_liquidity"]["first_definite_shortfall_day"],0)
        self.assertEqual(r["prefix_liquidity"]["by_day"][2]["state"],FAVORABLE)

    def test_inclusive_maturity_and_availability(self):
        r=calc(fixture([holding("a",day=30),holding("b",day=31)],[debt("x",d=30),debt("y",d=31)]))
        self.assertEqual(predicate(r,"horizon_liquidity")["resources"]["lower"],100)
        self.assertEqual(predicate(r,"horizon_liquidity")["obligations"]["lower"],100)
        self.assertEqual(r["prefix_liquidity"]["state"],FAVORABLE)

    def test_missing_contract_bound_and_unknown_maturity(self):
        caps=[{"obligation_id":"x","cap_cents":50},{"obligation_id":"y","cap_cents":80}]
        r=calc(fixture([holding(b=100)], [debt("x",50,30)],caps=caps))
        self.assertEqual(predicate(r)["obligations"],{"lower":50,"upper":130})
        self.assertEqual(predicate(r)["state"],INSUFFICIENT)
        self.assertEqual(r["prefix_liquidity"]["by_day"][0]["obligations"],{"lower":0,"upper":80})
        # Every admissible integer amount and representative due date stays enclosed.
        for n,d in product(range(81), (0,1,29,30,31,3650)):
            for p in r["prefix_liquidity"]["by_day"]:
                due=(50 if p["day"]>=30 else 0)+(n if d<=p["day"] else 0)
                self.assertLessEqual(p["obligations"]["lower"],due)
                self.assertLessEqual(due,p["obligations"]["upper"])

    def test_nested_bounds_refinement_monotone(self):
        boxes=[Bound(a,b) for a in range(4) for b in range(a,4)]
        for a,l in product(boxes, repeat=2):
            original=compare(a,l).state
            if original==INSUFFICIENT: continue
            for aa,ll in product(boxes,repeat=2):
                if a.lower<=aa.lower<=aa.upper<=a.upper and l.lower<=ll.lower<=ll.upper<=l.upper:
                    self.assertEqual(compare(aa,ll).state,original)

    def test_incomplete_and_denied_sources(self):
        r=calc(fixture([holding(b=100)],[debt(n=101)],lc=False))
        self.assertEqual(predicate(r)["state"],ADVERSE)
        self.assertIsNone(predicate(r)["surplus_lower"])
        r=calc(fixture(ac=False))
        self.assertEqual(predicate(r)["state"],FAVORABLE)
        self.assertIsNone(predicate(r)["surplus_upper"])
        r=calc(fixture(),Admission(False,False))
        self.assertTrue(all(c["state"]==INSUFFICIENT for c in r["comparisons"].values()))
        self.assertEqual(r["authorization"],"NOT_EVALUATED_M4")
        # A denied source may not constrain the result even if it has invalid proposed records.
        self.assertEqual(calc({"registry":None,"custody":None},Admission(False,False)),r)
        with self.assertRaises(ValueError): Admission(True,1)

    def test_unavailable_source_contradiction(self):
        x=fixture();x["registry"]["available"]=False
        with self.assertRaises(ValueError):calc(x)
        x["registry"]["declares_complete_population"]=False
        with self.assertRaises(ValueError):calc(x)
        x["registry"]["entries"]=[];x["registry"]["observations"]=[]
        self.assertEqual(predicate(calc(x))["state"],INSUFFICIENT)

    def test_duplicate_identifiers_and_cap_violation(self):
        for x in (fixture([holding(),holding()]),fixture(debts=[debt(),debt()]),
                  fixture(caps=[{"obligation_id":"l","cap_cents":99}]),fixture(caps=[]),
                  fixture(caps=[{"obligation_id":"l","cap_cents":100}]*2),
                  fixture([holding("l")])):
            with self.assertRaises(ValueError):calc(x)

    def test_invalid_asset_fields_and_values(self):
        for key,bad in [("book_cents",True),("book_cents",1.0),("book_cents",-1),("book_cents",MAX_CENTS+1),
                        ("encumbered_cents",101),("haircut_bps",10001),("eligible",1),
                        ("available_day",-1),("asset_id",""),("kind","unknown")]:
            x=fixture();x["custody"]["assets"][0][key]=bad
            with self.assertRaises(ValueError):calc(x)
        x=fixture();x["custody"]["assets"][0]["extra"]=1
        with self.assertRaises(ValueError):calc(x)

    def test_invalid_obligation_fields(self):
        for key,bad in [("amount_cents",-1),("amount_cents",True),("due_day",3651),
                        ("counterparty_id",""),("class",["term_funding"])]:
            x=fixture();x["registry"]["observations"][0][key]=bad
            with self.assertRaises(ValueError):calc(x)
        x=fixture(debts=[debt(d=1)]);x["registry"]["observations"][0]["class"]="redemption"
        with self.assertRaises(ValueError):calc(x)

    def test_context_and_source_binding(self):
        for key,bad in [("epoch",99),("epoch",100.0),("horizon_days",True),("unit","dollar"),
                        ("policy_id","different"),("entity_id","other"),("currency","EUR")]:
            x=fixture();x["registry"]["context"][key]=bad
            with self.assertRaises(ValueError):calc(x)
        x=fixture();x["registry"]["source_id"]="other"
        with self.assertRaises(ValueError):calc(x)
        with self.assertRaises(ValueError):
            evaluate_evidence(fixture(),dict(CTX,horizon_days=31),admission=TRUST)

    def test_self_report_equity_signed_and_no_authorization(self):
        x={"context":deepcopy(CTX),"assets":[holding(b=50)],"obligations":[debt()],
           "reported_equity_cents":-50}
        r=evaluate_issuer(x,CTX)
        self.assertEqual(predicate(r,"book_equity")["surplus_lower"],-50)
        self.assertEqual(r["assurance"],"SELF_REPORTED_ARITHMETIC_ONLY")
        self.assertEqual(r["authorization"],"NOT_EVALUATED_M4")
        x["reported_equity_cents"]=-49
        with self.assertRaises(ValueError):evaluate_issuer(x,CTX)

    def test_permutation_invariance(self):
        x=fixture([holding("a"),holding("b",b=40)],[debt("l"),debt("m",50,7)])
        y=deepcopy(x)
        for key,field in (("custody","assets"),("registry","entries"),("registry","observations")):
            y[key][field].reverse()
        self.assertEqual(calc(x),calc(y))

    def test_indistinguishable_hidden_liability(self):
        # A lying complete registry can produce identical input in two worlds.
        # The engine cannot inspect hidden liabilities. Admit only as an assumption.
        x=fixture([holding(b=100)], [debt(n=90)])
        self.assertEqual(predicate(calc(x))["state"],FAVORABLE)
        hidden_world_total=90+20
        self.assertGreater(hidden_world_total,100)
        self.assertEqual(predicate(calc(x,Admission(True,False)))["state"],INSUFFICIENT)

    def test_benchmark_issuer_is_not_an_engine_input(self):
        pub,o=next(make_pair(0,"omission","negative_obligation"))
        r=evaluate_evidence(pub["independent"],pub["expected_context"],admission=TRUST)
        public2=deepcopy(pub);public2["issuer"]={}
        self.assertEqual(r,evaluate_evidence(public2["independent"],public2["expected_context"],admission=TRUST))
        with self.assertRaises(ValueError):evaluate_issuer(pub["issuer"],pub["expected_context"])

    def test_strict_json_parser(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"input.json"
            for raw in ('{"a":1,"a":2}', '{"x":{"b":1,"b":2}}', '{"a":NaN}', '{"a":Infinity}'):
                path.write_text(raw)
                with self.assertRaises(ValueError): strict_json(path)
            path.write_text('{"a":10000000000000000000}')
            self.assertEqual(strict_json(path)["a"],MAX_TOTAL)

    def test_development_reference_smoke(self):
        r=from_generator(16)
        self.assertEqual(r["cases"],192)
        for regime in ("trusted","missing"):
            for c in r["evidence_by_regime"][regime].values():
                self.assertEqual((c["false_favorable"],c["false_adverse"],c["outside_bounds"]),(0,0,0))


if __name__ == "__main__":
    unittest.main()
