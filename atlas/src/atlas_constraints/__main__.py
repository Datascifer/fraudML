"""Research CLI: conditional arithmetic or development-only QA."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .engine import Admission, evaluate_evidence, evaluate_issuer
from .qa import from_bundle, from_generator


def strict_json(path):
    def unique(pairs):
        result = {}
        for k, v in pairs:
            if k in result:
                raise ValueError("duplicate JSON key")
            result[k] = v
        return result

    def reject_constant(s):
        raise ValueError("nonfinite JSON value")

    return json.loads(path.read_text(), object_pairs_hook=unique, parse_constant=reject_constant)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    evaluate = subs.add_parser("evaluate", help="read one public fixture object (JSON)")
    evaluate.add_argument("--input", required=True, type=Path)
    evaluate.add_argument("--expected-context", required=True, type=Path,
                          help="separate caller-provided approved scope (JSON)")
    evaluate.add_argument("--assume-custody", action="store_true")
    evaluate.add_argument("--assume-registry", action="store_true")
    evaluate.add_argument("--self-reported", action="store_true")
    qa = subs.add_parser("qa", help="development QA only; compares to separate oracle")
    g = qa.add_mutually_exclusive_group(required=True)
    g.add_argument("--bundle", type=Path)
    g.add_argument("--seeds", type=int)
    args = parser.parse_args()
    try:
        if args.command == "qa":
            result = from_bundle(args.bundle) if args.bundle else from_generator(args.seeds)
        else:
            pub = strict_json(args.input)
            ctx = strict_json(args.expected_context)
            if args.self_reported:
                if args.assume_custody or args.assume_registry:
                    parser.error("self-reported mode does not admit independent evidence")
                result = evaluate_issuer(pub["issuer"], ctx)
            else:
                result = evaluate_evidence(pub["independent"], ctx,
                                           admission=Admission(args.assume_custody, args.assume_registry))
    except (ValueError, TypeError, KeyError, OSError) as exc:
        parser.exit(2, f"Rejected input (no authorization): {exc}\n")
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
