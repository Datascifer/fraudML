"""Test research sidecar with invented rows, not licensed source payloads."""
import csv
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from atlas_bench.market_blend import generate_market, validate_market, ensure_outside_git


class MarketBlendTests(unittest.TestCase):
    def source(self,root):
        p=root/"source";p.mkdir()
        # Invented test values; marker exercises the local license gate only.
        (p/"LICENSE.txt").write_text("TEST synthetic fixture license marker: Attribution-NonCommercial 4.0")
        for asset in ("usdc","dai"):
            (p/(asset+".csv")).write_text(
                "time,PriceUSD,SplyCur\n"
                "2018-12-31,1,100\n"
                "2019-01-01,1.001,100.00000000000000001\n"
                "2019-01-02,,100\n"
                "2023-03-11,0.95,200\n"
                "2025-01-01,1,300\n")
        return p

    def test_two_synthetic_per_observed_and_missing_not_imputed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);src=self.source(root);out=root/"out"
            r=generate_market(src,out,True)
            self.assertEqual((r["observed"],r["synthetic"],r["total"]),(4,8,12))
            self.assertEqual(r["source_stats"]["DAI"]["excluded_missing_or_nonpositive"],1)
            self.assertEqual(r,validate_market(src,out))
            self.assertEqual(r,generate_market(src,root/"repeat",True))
            self.assertEqual((out/"market_blend.csv").read_bytes(),(root/"repeat/market_blend.csv").read_bytes())

    def test_research_acknowledgement_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            with self.assertRaises(ValueError):generate_market(self.source(root),root/"out")
            self.assertFalse((root/"out").exists())

    def test_git_path_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);(p/".git").mkdir()
            with self.assertRaises(ValueError):ensure_outside_git(p/"restricted-output")

    def test_reject_changed_license_and_duplicate_source_date(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);src=self.source(root)
            (src/"LICENSE.txt").write_text("unknown")
            with self.assertRaises(ValueError):generate_market(src,root/"out",True)
            (src/"LICENSE.txt").write_text("test Attribution-NonCommercial 4.0")
            with (src/"usdc.csv").open("a") as f:f.write("2019-01-01,1,99\n")
            with self.assertRaisesRegex(ValueError,"duplicate source date"):generate_market(src,root/"out",True)

    def test_reject_label_or_scenario_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);src=self.source(root);out=root/"out"
            generate_market(src,out,True)
            f=out/"market_blend.csv"
            with f.open(newline="") as stream:
                reader=csv.DictReader(stream);fields=reader.fieldnames;rows=list(reader)
            modified=next(r for r in rows if r["is_synthetic"]=="1");modified["price_usd"]="999"
            with f.open("w",newline="") as stream:
                writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)
            with self.assertRaisesRegex(ValueError,"synthetic price"):validate_market(src,out)


if __name__=="__main__":unittest.main()
