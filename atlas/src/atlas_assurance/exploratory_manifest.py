"""Check this exploratory ATLAS snapshot, with optional immutable Git history check."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess

PROFILE = "atlas-exploratory-manifest-v1"
MANIFEST = "research/EXPLORATORY_MANIFEST.json"
HISTORICAL = (
    ("02e43d698b3695a4adf29cc2185c5b2ef4a09e1b", "research/R5_REVIEW_MANIFEST.json", 166),
    ("cb2e552f3c8a1489a73af8285e17e0e56eaeec76", "research/R32_REVIEW_MANIFEST.json", 185),
    ("407068ad844d7f9fb89540386ffbb21ecad4f7bc", "research/R32BD_REVIEW_MANIFEST.json", 194),
)


def verify(root: Path | None = None) -> dict:
    root = (root or Path(__file__).resolve().parents[2]).resolve()
    record = json.loads((root / MANIFEST).read_text())
    if record["profile"] != PROFILE or not record["files"]:
        raise ValueError("invalid manifest")
    for name, digest in record["files"].items():
        path = (root / name).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError(f"invalid path: {name}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"hash mismatch: {name}")
    return {"profile": PROFILE, "matched": len(record["files"])}


def historical(repo: Path) -> list[dict]:
    """Verify older manifests against their own Git blobs, never the new tree."""
    def read(commit: str, name: str) -> bytes:
        return subprocess.check_output(["git", "-C", str(repo), "show", f"{commit}:atlas/{name}"])
    results = []
    for commit, name, count in HISTORICAL:
        records = json.loads(read(commit, name))["files"]
        if len(records) != count:
            raise ValueError(f"unexpected count at {commit}")
        for path, digest in records.items():
            if hashlib.sha256(read(commit, path)).hexdigest() != digest:
                raise ValueError(f"historical mismatch: {commit}:{path}")
        results.append({"commit": commit, "manifest": name, "matched": count})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--historical-repo", type=Path)
    args = parser.parse_args()
    report = verify()
    if args.historical_repo is not None:
        report["historical"] = historical(args.historical_repo.resolve())
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
