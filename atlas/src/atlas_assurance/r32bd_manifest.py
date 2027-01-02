"""Verify hashes of the R3.2b/d review snapshot, not authenticity or approval."""
import hashlib
import json
from pathlib import Path


def verify(root=None):
    root = Path(root or Path(__file__).resolve().parents[2]).resolve()
    manifest = json.loads((root/"research"/"R32BD_REVIEW_MANIFEST.json").read_text())
    if manifest.get("profile") != "r32bd-review-manifest-v1":
        raise ValueError("unsupported profile")
    files = manifest["files"]
    if not isinstance(files,dict) or not files:
        raise ValueError("empty manifest")
    for name,want in files.items():
        path=(root/name).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError(f"invalid path: {name}")
        if hashlib.sha256(path.read_bytes()).hexdigest()!=want:
            raise ValueError(f"hash mismatch: {name}")
    return {"profile":manifest["profile"],"matched":len(files)}


if __name__=="__main__":
    print(json.dumps(verify(),sort_keys=True))
