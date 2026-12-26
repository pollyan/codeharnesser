import argparse
import json

from pathlib import Path

from . import CASES, PILOT, REPOS
from .snapshots import check_output, prepare
from .runner import run_batch


def main():
    parser = argparse.ArgumentParser(prog="python3 -B -m evals")
    parser.add_argument("action", choices=["list", "prepare", "run"])
    parser.add_argument("--case", action="append", choices=PILOT)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--cache", type=Path, default=Path("dist/eval-cache"))
    parser.add_argument("--mode", choices=["offline", "live"], default="offline")
    parser.add_argument("--variant", choices=["both", "candidate", "baseline"], default="both")
    parser.add_argument("--out", type=Path, default=Path("dist/eval-runs"))
    parser.add_argument("--model", default="gpt-6.3-astra")
    parser.add_argument("--effort", default="high")
    args = parser.parse_args()
    cases = [CASES[c] for c in PILOT if not args.case or c in args.case]
    if args.action == "run":
        try:
            check_output(args.cache, args.out)
        except ValueError as error:
            parser.error(str(error))
        return run_batch(args, cases)
    if args.action == "prepare":
        try:
            for name in dict.fromkeys(c["repo"] for c in cases):
                prepare(args.cache, REPOS[name])
        except (OSError, ValueError) as error:
            parser.error(str(error))
    if args.json:
        print(json.dumps(cases, ensure_ascii=False, indent=2))
    else:
        for case in cases:
            print("{id} {repo} {commit} {prompt}".format(**case))


if __name__ == "__main__":
    raise SystemExit(main())
