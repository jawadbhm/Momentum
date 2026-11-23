"""Aggregate the anonymous JSON feedback files from the requirements workspace."""

import argparse
import json
import math
from pathlib import Path
import re
from statistics import median

USABILITY = ("ready", "minor_edits", "major_rework", "unusable")


def positive(value):
    return type(value) in (int, float) and math.isfinite(value) and value > 0


def aggregate(files):
    responses = {}
    for file in files:
        row = json.loads(file.read_text())
        if not isinstance(row, dict) or not isinstance(row.get("participant_code"), str):
            raise ValueError(f"Invalid pilot response: {file.name}")
        code = row["participant_code"].upper()
        if (
            row.get("schema") != 1
            or not re.fullmatch(r"[A-Z0-9-]{3,24}", code)
            or not positive(row.get("manual_minutes"))
            or not positive(row.get("ai_draft_seconds"))
            or row.get("usability") not in USABILITY
        ):
            raise ValueError(f"Invalid pilot response: {file.name}")
        if code in responses:
            raise ValueError(f"Duplicate participant code: {code}")
        responses[code] = row
    manual = [row["manual_minutes"] for row in responses.values()]
    ai = [row["ai_draft_seconds"] / 60 for row in responses.values()]
    usable = sum(row["usability"] in USABILITY[:2] for row in responses.values())
    return {
        "participants": len(responses),
        "median_manual_minutes": round(median(manual), 2),
        "median_ai_draft_minutes": round(median(ai), 2),
        "median_minutes_saved_per_pair": round(median(a - b for a, b in zip(manual, ai)), 2),
        "ready_with_minor_edits_or_better": usable,
        "ready_with_minor_edits_or_better_pct": round(100 * usable / len(responses), 1),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs="+")
    args = parser.parse_args()
    try:
        print(json.dumps(aggregate(args.files), indent=2))
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
