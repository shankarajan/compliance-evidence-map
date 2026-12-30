import argparse
import json
import sys
from datetime import date
from pathlib import Path

from .check import CONTROLS, FRAMEWORKS, check, references


def main():
    parser = argparse.ArgumentParser(prog="evidence_map")
    parser.add_argument("register", nargs="?", help="your evidence register, as JSON")
    parser.add_argument("--today", type=date.fromisoformat, default=date.today())
    parser.add_argument("--show", metavar="CONTROL", help="list the references for one control, or 'all'")
    args = parser.parse_args()
    try:
        if args.show:
            for control in CONTROLS if args.show == "all" else [args.show]:
                print(f"{control}: {CONTROLS[control]['what']}")
                for framework, name in FRAMEWORKS.items():
                    print(f"  {name}: {', '.join(references(control, framework)) or 'no direct match'}")
            return 0
        if not args.register:
            parser.error("give a register, or --show")
        findings, summary = check(json.loads(Path(args.register).read_text(encoding="utf-8")), args.today)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"error: {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    print("Current evidence, for the controls in this map only:")
    for name, have, total in summary:
        print(f"  {name}: {have} of {total}")
    print(f"Findings: {len(findings)}")
    for severity, control, text in findings:
        print(f"  {severity:<6} {control}: {text}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
