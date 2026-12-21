import argparse
import json
from dataclasses import asdict
from pathlib import Path

from . import ClaimResult, check


def print_table(results: list[ClaimResult]) -> None:
    print("Verdict       Score  Claim")
    print("-" * 72)
    for row in results:
        print(f"{row.verdict:13} {row.score:.2f}   {row.claim}")
        print(f"  Evidence: {row.evidence or '(none)'}")
        print(f"  Reason:   {row.reason}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Check an answer against a policy.")
    parser.add_argument("--case", type=Path)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--answer", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        if args.case:
            if args.reference or args.answer:
                parser.error("Use --case alone or --reference and --answer together")
            case = json.loads(args.case.read_text(encoding="utf-8"))
            reference = args.case.parent / case["reference_file"]
            answer = case["answer"]
        elif args.reference and args.answer:
            reference = args.reference
            answer = args.answer.read_text(encoding="utf-8")
        else:
            parser.error("Provide --case or both --reference and --answer")
        results = check(reference.read_text(encoding="utf-8"), answer)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))

    if args.json:
        print(json.dumps([asdict(row) for row in results], indent=2))
    else:
        print_table(results)


if __name__ == "__main__":
    main()
