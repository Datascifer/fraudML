"""Verify the content manifest from the R3.2 packet (run from atlas)."""
import hashlib
import json
from pathlib import Path


def verify(root=None):
    root = Path(root or Path(__file__).resolve().parents[2]).resolve()
    manifest = json.loads((root/"research"/"R32_REVIEW_MANIFEST.json").read_text())
    if manifest["profile"] != "r32-review-manifest-v1":
        raise ValueError("unsupported manifest")
    paths = manifest["files"]
    if not isinstance(paths, dict) or not paths:
        raise ValueError("empty manifest")
    for name, wanted in paths.items():
        path = (root/name).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError(f"invalid path: {name}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != wanted:
            raise ValueError(f"hash mismatch: {name}")
    return {"matched": len(paths), "profile": manifest["profile"]}


if __name__ == "__main__":
    print(json.dumps(verify(), sort_keys=True))
