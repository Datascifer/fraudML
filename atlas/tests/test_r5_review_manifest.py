import sys,unittest,json,tempfile,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from r5_review import verify_manifest,MANIFEST,REPORT

class ReviewManifestTests(unittest.TestCase):
    def test_manifest_verification_and_mutation(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);(root/"research").mkdir()
            f=root/"data.txt";f.write_bytes(b"known")
            p=root/MANIFEST;m={"profile":"atlas-r5-review-manifest-v1","excluded":[MANIFEST,REPORT],"files":{"data.txt":hashlib.sha256(b"known").hexdigest()}}
            p.write_text(json.dumps(m))
            self.assertEqual(verify_manifest(root)["matched_files"],1)
            f.write_bytes(b"changed")
            with self.assertRaises(ValueError):verify_manifest(root)
            m["files"]={"../escape":"0"*64};p.write_text(json.dumps(m))
            with self.assertRaises(ValueError):verify_manifest(root)
