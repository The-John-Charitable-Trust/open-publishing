"""Python 3 counterpart of ReadMilestoneReceipt.cs.

python read_milestone_receipt.py <installer/.local/jaws-step-<x>-acceptance.<environment>.generated.json>
Reads a JAWS milestone receipt (Steps B to I). Read-only: it never approves,
edits a receipt or starts the next step.
"""
import json
import sys
from pathlib import Path

OPTIONAL_FIELDS = ("EnvironmentName", "LiveIncident", "SecondConversationRecorded", "CustomerInstallationAccepted")


def main():
    if len(sys.argv) != 2:
        print("Provide the milestone receipt JSON path.", file=sys.stderr)
        return 2
    try:
        receipt = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
        result = receipt["Result"]
        print(f"Result: {result}")
        # Optional fields differ by step; print the ones this receipt contains.
        for name in OPTIONAL_FIELDS:
            if name in receipt:
                value = receipt[name]
                print(f"{name}: {value if isinstance(value, str) else json.dumps(value)}")
        return 0 if result == "PASS" else 1
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Cannot read milestone receipt: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
