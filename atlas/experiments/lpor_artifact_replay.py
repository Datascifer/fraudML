"""Opt-in, fixed-fixture replay of the authors' LPOR artifact.

No network access, no institution data, no prospective ATLAS seeds. The caller
must have an authorized local clone at the pinned commit and Pydantic 2.
Only manually inspected modules are extracted. Results are task-specific
implementation diagnostics, not a full reproduction or security audit.
"""
from __future__ import annotations

import argparse
import csv
from decimal import Decimal
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

PIN = "c9098b19b7fafd9313a14612a468c9717292055f"
MODULES = (
    "lpor/__init__.py",
    "lpor/core/__init__.py",
    "lpor/core/ledger.py",
    "lpor/core/merkle.py",
    "lpor/core/tokenizer.py",
    "lpor/core/detectability.py",
    "lpor/models/__init__.py",
    "lpor/models/schemas.py",
    "lpor/verifier/__init__.py",
    "lpor/verifier/auditor.py",
    "lpor/verifier/user.py",
)


def blob(checkout: Path, name: str) -> bytes:
    return subprocess.check_output(
        ["git", "-C", str(checkout), "show", f"{PIN}:{name}"]
    )


def run(checkout: Path) -> dict:
    # Do not execute arbitrary working-tree code or download dependencies.
    checkout = checkout.resolve()
    head = subprocess.check_output(
        ["git", "-C", str(checkout), "rev-parse", "HEAD"], text=True
    ).strip()
    if head != PIN:
        raise ValueError(f"expected exact reviewed LPOR commit {PIN}")
    import pydantic

    with tempfile.TemporaryDirectory(prefix="atlas-lpor-fixture-") as tmp:
        root = Path(tmp)
        hashes = {}
        for name in MODULES:
            raw = blob(checkout, name)
            dest = root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(raw)
            hashes[name] = hashlib.sha256(raw).hexdigest()
        sys.path.insert(0, str(root))
        try:
            from lpor.core.detectability import generate_table_iv
            from lpor.core.ledger import PLLWriter
            from lpor.core.merkle import MerkleTree
            from lpor.core.tokenizer import tokenize_balance
            from lpor.models.schemas import UserBalance
            from lpor.verifier.auditor import verify_auditor
            from lpor.verifier.user import verify_user_inclusion

            epoch = "2026-01-15"
            users = [UserBalance(user_id="fixture-A", balance=Decimal("3.12")),
                     UserBalance(user_id="fixture-B", balance=Decimal("1.25"))]
            truth = sum((u.balance for u in users), Decimal(0))
            tokens = [tokenize_balance(u, epoch) for u in users]

            def write(name, groups):
                path = root / name
                with PLLWriter(path, epoch) as writer:
                    for group in groups:
                        for token in group:
                            writer.write_token(token)
                    writer.finalize()
                return path

            full = write("full.csv", tokens)
            omitted = write("omitted.csv", tokens[:1])
            full_root = MerkleTree().build_from_pll(full)
            omitted_root = MerkleTree().build_from_pll(omitted)
            # This deliberately malformed *toy* record tests enforcement of
            # explicit nonnegativity and user amount binding independently.
            modified = root / "modified.csv"
            with full.open(newline="") as src, modified.open("w", newline="") as dst:
                reader = csv.DictReader(src)
                writer = csv.DictWriter(dst, fieldnames=reader.fieldnames)
                writer.writeheader()
                rows = list(reader)
                rows[0]["value"] = "-0.01"
                writer.writerows(rows)
            modified_root = MerkleTree().build_from_pll(modified)

            def observe(name, path, expected_root):
                result = verify_auditor(path, expected_root, epoch)
                per_user = [verify_user_inclusion(path, u.user_id, u.balance, epoch)
                            for u in users]
                return {
                    "case": name, "auditor_pass": result.verification_passed,
                    "root_match": result.roots_match, "ledger_total": str(result.total_sum),
                    "known_fixture_total": str(truth),
                    "all_user_uuids_present": [r.all_included for r in per_user],
                    "user_matched_value_sums": [
                        str(sum((x.value for x in r.found_records), Decimal(0)))
                        for r in per_user
                    ],
                    "record_count": result.record_count,
                }

            observations = [
                observe("complete", full, full_root),
                observe("omission_against_original_commitment", omitted, full_root),
                observe("omission_with_own_consistent_commitment", omitted, omitted_root),
                observe("malformed_row_against_original_commitment", modified, full_root),
                observe("malformed_row_with_own_consistent_commitment", modified, modified_root),
            ]
            expected = [
                (True, [True, True], "4.37"),
                (False, [True, False], "3.12"),
                (True, [True, False], "3.12"),
                (False, [True, True], "3.36"),
                (True, [True, True], "3.36"),
            ]
            for item, (passed, inclusion, total) in zip(observations, expected, strict=True):
                if (item["auditor_pass"], item["all_user_uuids_present"],
                    item["ledger_total"]) != (passed, inclusion, total):
                    raise AssertionError(f"unexpected fixed-fixture verdict: {item}")
            if observations[-1]["user_matched_value_sums"] != ["2.11", "1.25"]:
                raise AssertionError("unexpected malformed-row matched values")
            printed_percent = [0.995, 9.52, 39.35, 63.45, 99.41]
            table = []
            for entry, printed in zip(generate_table_iv(), printed_percent, strict=True):
                recomputed = 100 * entry.detection_probability
                p = Fraction(str(entry.participation_rate))
                exact = 100 * (1 - (1 - p) ** entry.omitted_users)
                if abs(recomputed - float(exact)) > 1e-9:
                    raise AssertionError("artifact probability differs from exact rational reference")
                table.append({"p": entry.participation_rate, "k": entry.omitted_users,
                              "paper_percent": printed,
                              "recomputed_percent": round(recomputed, 8),
                              "difference_pp": round(recomputed - printed, 8)})
        finally:
            sys.path.remove(str(root))
    return {
        "profile": "atlas-lpor-fixed-fixture-v1",
        "source": {"repository": "https://github.com/soccerplayer09/lpor-reference-implementation",
                   "commit": PIN, "license": "Apache-2.0",
                   "license_sha256": hashlib.sha256(blob(checkout, "LICENSE")).hexdigest(),
                   "paper_sha256": hashlib.sha256(blob(checkout, "docs/lpor-paper.pdf")).hexdigest(),
                   "executed_module_sha256": hashes},
        "environment": {"python": platform.python_version(), "pydantic": pydantic.__version__},
        "scope": "fixed toy cases, no live system, no prospective samples or security audit",
        "cases": observations, "table_iv": table,
        "paper_table_iii_generation_seconds": 880.89,
        "seconds_to_minutes": round(880.89 / 60, 4),
        "paper_prose_generation_minutes": 10.5,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.checkout), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
