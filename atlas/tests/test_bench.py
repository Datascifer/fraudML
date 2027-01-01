"""M2 tests; all fixtures are invented and local, no network or paid dependency."""
import copy
from pathlib import Path
import json
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))

from atlas_bench.__main__ import generate
from atlas_bench.generator import make_pair, cases
from atlas_bench.model import (Stream, STRATA, REGIMES, FAMILIES, canonical, digest,
                               asset_reserve, snapshot_totals)
from atlas_bench.validation import validate_bundle, validate_case, replay, metrics, file_hash


class BenchTests(unittest.TestCase):
    def test_deterministic_stream_domain_and_ranges(self):
        a,b=Stream("development",0),Stream("development",0)
        x=[a.below(7) for _ in range(50)]
        self.assertEqual(x,[b.below(7) for _ in range(50)])
        self.assertTrue(all(0<=i<7 for i in x))
        self.assertNotEqual(x,[Stream("reserved-pilot",0,i).below(7) for i in range(50)])
        with self.assertRaises(ValueError):a.below(0)

    def test_fixed_point_rounding_and_large_integer(self):
        a={"book_cents":9007199254740993,"encumbered_cents":1,
           "haircut_bps":1,"eligible":True,"available_day":0}
        # This exceeds the explicit fixture amount bound; reject rather than round.
        with self.assertRaises(ValueError):asset_reserve(a)
        a["book_cents"]=101
        self.assertEqual(asset_reserve(a),99)
        a["encumbered_cents"]=102
        with self.assertRaises(ValueError):asset_reserve(a)
        a["encumbered_cents"]=0;a["book_cents"]=True
        with self.assertRaises(ValueError):asset_reserve(a)

    def test_zero_exact_boundary(self):
        m=snapshot_totals([],[])
        self.assertEqual(m["reserve_surplus_cents"],0)
        self.assertTrue(m["economic_coverage"])
        self.assertTrue(m["liquidity_coverage"])

    def test_all_families_and_regimes(self):
        n=0
        for stratum,families in FAMILIES.items():
            for family in families:
                pair=list(make_pair(5,stratum,family))
                self.assertEqual(len(pair),3)
                issuers=[p["issuer"] for p,_ in pair]
                self.assertTrue(all(x==issuers[0] for x in issuers))
                for p,o in pair:
                    validate_case(p,o);n+=1
                    self.assertEqual(o["issuer_reference_consistent"],family=="clean")
        self.assertEqual(n,30)

    def test_replay_and_reference_for_32_seeds(self):
        for p,o in cases(32):
            validate_case(p,o)
            t=o["truth"]
            self.assertEqual(metrics(t),t["metrics"])
            self.assertEqual(replay(t)[0],6)

    def test_posting_tampering_unbalanced_and_wrong_direction(self):
        _,o=next(make_pair(2,"clean"))
        t=copy.deepcopy(o["truth"]);t["entries"][1]["lines"][0]["cents"]+=1
        with self.assertRaises(ValueError):replay(t)
        t=copy.deepcopy(o["truth"])
        # Still balanced after changing both roles, but funding is no longer funding.
        for x in t["entries"][1]["lines"]:x["side"]="credit" if x["side"]=="debit" else "debit"
        with self.assertRaises(ValueError):replay(t)

    def test_oracle_tampering_rejected(self):
        p,o=next(make_pair(2,"clean"))
        o["truth"]["metrics"]["economic_coverage"]=not o["truth"]["metrics"]["economic_coverage"]
        with self.assertRaises(ValueError):validate_case(p,o)

    def test_nested_label_leak_rejected_even_if_digest_updated(self):
        p,o=next(make_pair(2,"clean"))
        p["independent"]["registry"]["family"]="clean";o["input_digest"]=digest(p)
        with self.assertRaisesRegex(ValueError,"schema or label leakage"):validate_case(p,o)

    def test_issuer_balance_identity_is_not_completeness(self):
        p,o=next(make_pair(7,"omission","omit_obligation"))
        issuer=p["issuer"]
        self.assertEqual(sum(a["book_cents"] for a in issuer["assets"]),
                         sum(x["amount_cents"] for x in issuer["obligations"])+issuer["reported_equity_cents"])
        self.assertFalse(o["issuer_reference_consistent"])
        validate_case(p,o)

    def test_trusted_bound_partial_and_missing(self):
        checks=set()
        for s in range(12):
            for p,o in make_pair(s,"clean"):
                _,_,status=validate_case(p,o);checks.add(status)
        self.assertEqual(checks,{"complete","bounded_partial","unbounded","untrusted"})

    def test_corrupt_registry_cap_rejected(self):
        p,o=next(make_pair(2,"clean"))
        p["independent"]["registry"]["entries"][0]["cap_cents"]=0
        o["input_digest"]=digest(p)
        with self.assertRaises(ValueError):validate_case(p,o)

    def test_missing_outage_cannot_be_claimed_complete(self):
        p,o=list(make_pair(3,"clean"))[1]
        p["independent"]["registry"]["declares_complete_population"]=True
        o["input_digest"]=digest(p)
        with self.assertRaises(ValueError):validate_case(p,o)

    def test_collusion_label_only_if_actual_shared_omission(self):
        found=0
        for seed in range(32):
            for stratum in STRATA:
                p,o=list(make_pair(seed,stratum))[2]
                if o["source_corruption"]=="issuer_aligned_population":
                    found+=1
                    self.assertEqual(o["family"],"omit_obligation")
                    validate_case(p,o)
        self.assertGreater(found,0)

    def test_stage_group_identifiers_and_pairing(self):
        pairs={};cases_seen=set();entities=set()
        for p,o in cases(8):
            self.assertNotIn(p["case_id"],cases_seen);cases_seen.add(p["case_id"])
            key=(o["cluster_seed"],o["stratum"])
            fp=digest([o["truth"],p["issuer"]])
            if key in pairs:self.assertEqual(pairs[key],fp)
            else:
                pairs[key]=fp
                entity=p["expected_context"]["entity_id"]
                self.assertNotIn(entity,entities);entities.add(entity)
        self.assertEqual(len(pairs),32)
        self.assertEqual(len(cases_seen),96)

    def test_bytewise_reproducible_bundle_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            a,b=Path(tmp)/"a",Path(tmp)/"b"
            report=generate(a,4);self.assertEqual(report,generate(b,4))
            for f in ("inputs.jsonl","oracle.jsonl","manifest.json","validation.json"):
                self.assertEqual((a/f).read_bytes(),(b/f).read_bytes())
            self.assertEqual(report["totals"]["cases"],48)
            with self.assertRaises(FileExistsError):generate(a,4)

    def test_file_integrity_rejects_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"bundle";generate(p,2)
            with (p/"inputs.jsonl").open("ab") as f:f.write(b"\n")
            with self.assertRaisesRegex(ValueError,"digest/size mismatch"):validate_bundle(p)

    def test_semantic_rejection_even_with_rehashed_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"bundle";generate(p,2)
            lines=(p/"oracle.jsonl").read_bytes().splitlines()
            o=json.loads(lines[0]);o["truth"]["metrics"]["reserve_cents"]+=1
            lines[0]=canonical(o)
            (p/"oracle.jsonl").write_bytes(b"\n".join(lines)+b"\n")
            m=json.loads((p/"manifest.json").read_bytes())
            m["files"]["oracle.jsonl"]={"bytes":(p/"oracle.jsonl").stat().st_size,
                                       "sha256":file_hash(p/"oracle.jsonl")}
            (p/"manifest.json").write_bytes(canonical(m)+b"\n")
            with self.assertRaisesRegex(ValueError,"reference metric mismatch"):validate_bundle(p)

    def test_invalid_inputs_fail(self):
        with self.assertRaises(ValueError):list(cases(0))
        with self.assertRaises(ValueError):list(make_pair(-1,"clean"))
        with self.assertRaises(ValueError):list(make_pair(1,"clean","omit_obligation"))


if __name__=="__main__":unittest.main()
