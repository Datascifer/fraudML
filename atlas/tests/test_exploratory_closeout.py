import hashlib
import json
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from atlas_assurance.exploratory_manifest import MANIFEST, PROFILE, verify


class ExploratoryCloseoutTests(unittest.TestCase):
    def test_manifest_fixture_checks_bytes(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "fixture.txt"
            target.write_bytes(b"fixture")
            manifest = root / MANIFEST
            manifest.parent.mkdir()
            manifest.write_text(json.dumps({"profile": PROFILE, "files": {
                "fixture.txt": hashlib.sha256(b"fixture").hexdigest()
            }}))
            self.assertEqual(verify(root)["matched"], 1)
            target.write_bytes(b"modified")
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                verify(root)

    def test_fixed_artifact_record_and_formula(self):
        # Verify the saved diagnostic, not independent upstream execution.
        root = Path(__file__).resolve().parents[1]
        record = json.loads((root / "experiments/LPOR_ARTIFACT_REPLAY.json").read_text())
        self.assertEqual(record["source"]["commit"], "c9098b19b7fafd9313a14612a468c9717292055f")
        self.assertEqual([c["auditor_pass"] for c in record["cases"]],
                         [True, False, True, False, True])
        self.assertEqual(record["cases"][2]["all_user_uuids_present"], [True, False])
        self.assertEqual(record["cases"][-1]["user_matched_value_sums"], ["2.11", "1.25"])
        for row in record["table_iv"]:
            exact = 100 * (1 - (1 - Fraction(str(row["p"]))) ** row["k"])
            self.assertAlmostEqual(row["recomputed_percent"], float(exact), places=7)
        self.assertEqual(record["seconds_to_minutes"], 14.6815)


if __name__ == "__main__":
    unittest.main()
