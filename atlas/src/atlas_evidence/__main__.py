"""Development-only reproducible signed reconciliation QA CLI."""
import argparse
import json
from pathlib import Path
from .qa import from_bundle, from_generator


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_mutually_exclusive_group(required=True)
    sub.add_argument("--bundle",type=Path)
    sub.add_argument("--seeds",type=int)
    args=parser.parse_args()
    print(json.dumps(from_bundle(args.bundle) if args.bundle else from_generator(args.seeds),
                     indent=2,sort_keys=True))


if __name__=="__main__":
    main()
