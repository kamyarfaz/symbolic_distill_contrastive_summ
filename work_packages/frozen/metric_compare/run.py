"""s360905's part of the shared Frozen benchmark. All inference runs on CPU."""
import argparse
from pathlib import Path

from pairs import FROZEN, SIZES, as_json


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    actions = cli.add_subparsers(dest="action", required=True)
    for command, help_text in (
        ("alignscore", "Score all 120 supplied summaries with official AlignScore-base"),
        ("reference", "Replay a public FLAN-T5 checkpoint for E2 only"),
        ("metric-compare", "Build agreement tables from existing scores"),
        ("check", "Recompute and check all comparison files without model downloads"),
    ):
        parser = actions.add_parser(command, help=help_text)
        parser.add_argument("--seed", type=int, choices=(42,), required=True)
        parser.add_argument("--root", type=Path, default=FROZEN,
                            help="Results root for a fresh replay (defaults to work_packages/frozen)")
        if command == "reference":
            parser.add_argument("--model", choices=SIZES, required=True)
        if command in ("metric-compare", "check"):
            parser.add_argument("--runs-root", type=Path, help="Team Frozen runs/ containing both sizes")
            parser.add_argument("--out-dir", type=Path, help="Separate directory for comparison outputs")
    args = cli.parse_args()
    if args.action == "alignscore":
        from scorers import alignscore
        alignscore(args.root / "analysis")
    elif args.action == "reference":
        from scorers import reference
        reference(args.model, args.root / "metric_compare/reference")
    else:
        from agreement import compare
        print(as_json(compare(args.root, args.runs_root, args.out_dir, verify=args.action == "check")), end="")


if __name__ == "__main__":
    main()
