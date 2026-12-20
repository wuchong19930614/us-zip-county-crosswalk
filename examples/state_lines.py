"""Run with Python 3.9+ to write one CSV record per multi-state ZCTA to stdout."""
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path


def aggregate(path):
    areas = defaultdict(Counter)
    with path.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            areas[row["zcta"]][row["stateAbbr"]] += Decimal(row["share"])
    return areas


def main():
    areas = aggregate(Path(__file__).resolve().parents[1] / "data" / "crosswalk.csv")
    matches = {key: value for key, value in areas.items() if len(value) > 1}
    writer = csv.writer(sys.stdout)
    writer.writerow(["zcta", "state_1", "share_1", "state_2", "share_2", "state_3", "share_3"])
    for code, states in sorted(matches.items()):
        if len(states) > 3:
            raise ValueError("More than three states in " + code)
        cells = []
        for state, share in sorted(states.items(), key=lambda pair: (-pair[1], pair[0])):
            cells.extend([state, format(share, ".3f")])
        writer.writerow([code] + cells + [""] * (6 - len(cells)))
    print(f"{len(matches)} of {len(areas)} ZCTAs span states.", file=sys.stderr)
    for threshold in (1, 5, 10, 25):
        cutoff = Decimal(threshold) / 100
        count = sum(sum(n >= cutoff for n in shares.values()) >= 2 for shares in matches.values())
        print(f"At least {threshold}% in each of two states: {count}", file=sys.stderr)


if __name__ == "__main__":
    main()
