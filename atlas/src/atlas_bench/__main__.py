"""CLI: generate explicitly development-only fixtures, or independently validate."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import tempfile

from . import SCHEMA, VERSION
from .generator import cases
from .model import canonical, STRATA, REGIMES
from .validation import file_hash, validate_bundle


def generate(output: Path, seed_count: int):
    output=output.resolve()
    if output.exists():raise FileExistsError(f"Refusing to overwrite {output}")
    if type(seed_count) is not int or not 1<=seed_count<=10000:raise ValueError("invalid seed count")
    output.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix=".atlas-bench-",dir=output.parent))
    try:
        with (tmp/"inputs.jsonl").open("wb") as f,(tmp/"oracle.jsonl").open("wb") as g:
            for public,oracle in cases(seed_count):
                f.write(canonical(public)+b"\n");g.write(canonical(oracle)+b"\n")
        files={name:{"bytes":(tmp/name).stat().st_size,"sha256":file_hash(tmp/name)}
               for name in ("inputs.jsonl","oracle.jsonl")}
        manifest={"schema":SCHEMA,"generator_version":VERSION,"partition":"development",
                  "seed_count":seed_count,"case_count":seed_count*len(STRATA)*len(REGIMES),
                  "strata":list(STRATA),"regimes":list(REGIMES),
                  "source_provenance":"procedural synthetic; no source datasets or external calibration",
                  "files":files}
        (tmp/"manifest.json").write_bytes(canonical(manifest)+b"\n")
        report=validate_bundle(tmp)
        (tmp/"validation.json").write_bytes(canonical(report)+b"\n")
        tmp.rename(output)
        return report
    except BaseException:
        shutil.rmtree(tmp,ignore_errors=True)
        raise


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest="command",required=True)
    gen=sub.add_parser("generate")
    gen.add_argument("--output",type=Path,required=True)
    gen.add_argument("--seeds",type=int,default=64)
    val=sub.add_parser("validate")
    val.add_argument("--input",type=Path,required=True)
    args=ap.parse_args()
    report=generate(args.output,args.seeds) if args.command=="generate" else validate_bundle(args.input)
    print(json.dumps(report,indent=2,sort_keys=True))

if __name__=="__main__":main()
