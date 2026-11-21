"""Python 3 comparison: python read_step_a_report.py <report.generated.json>."""
import json
import sys
from pathlib import Path


def main():
    if len(sys.argv) != 2:
        print("Provide the Step A JSON report path.", file=sys.stderr)
        return 2
    try:
        report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
        print(f"Step A: {report['Result']}")
        for check in report["Checks"]:
            print(f"{check['Name']}: {check['Result']}")
        # Read evidence only; never approve or launch Step B from this example.
        return 0 if report["Result"] == "PASS" else 1
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Cannot read Step A report: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
