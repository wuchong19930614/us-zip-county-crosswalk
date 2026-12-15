"""Validate the published prefix files and reproduce the national downloads."""
import argparse
import csv
import hashlib
import io
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ["zcta", "geoid", "name", "stateAbbr", "share"]


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return obj


def load():
    data = {}
    labels = {}
    counts = Counter()
    shards = sorted((ROOT / "zip").glob("*.json"))
    for file in shards:
        if not re.fullmatch(r"[0-9]{3}", file.stem):
            raise ValueError(file.name)
        shard = json.loads(file.read_text(encoding="utf-8"), object_pairs_hook=unique)
        for zcta, rows in shard.items():
            if not re.fullmatch(r"[0-9]{5}", zcta) or not zcta.startswith(file.stem) or not rows:
                raise ValueError(f"{file.name}: invalid ZCTA {zcta}")
            geos = set()
            states = Counter()
            parts = []
            for row in rows:
                if set(row) != set(FIELDS[1:]):
                    raise ValueError(f"{zcta}: unexpected fields")
                geo, name, state, share = (row[k] for k in FIELDS[1:])
                if not re.fullmatch(r"[0-9]{5}", geo) or geo in geos:
                    raise ValueError(f"{zcta}: invalid or duplicate county {geo}")
                geos.add(geo)
                if not re.fullmatch("[A-Z]{2}", state) or not name or not name[0].isalpha():
                    raise ValueError(f"{zcta}: invalid county label")
                if labels.setdefault(geo, (name, state)) != (name, state):
                    raise ValueError(f"{geo}: inconsistent labels")
                if type(share) not in (int, float) or not 0 <= share <= 1 or round(share, 3) != share:
                    raise ValueError(f"{zcta}: invalid share")
                units = round(share * 1000)
                parts.append(units)
                states[state] += units
            if abs(sum(parts) - 1000) > 1 or parts != sorted(parts, reverse=True):
                raise ValueError(f"{zcta}: unexpected share total or order")
            data[zcta] = rows
            counts["rows"] += len(rows)
            counts["multiple_counties"] += len(rows) > 1
            counts["two_counties_5pct"] += sum(p >= 50 for p in parts) >= 2
            counts["multiple_states"] += len(states) > 1
            counts["two_states_5pct"] += sum(p >= 50 for p in states.values()) >= 2
    counts.update(shards=len(shards), zctas=len(data), counties=len(labels))
    print(dict(counts))
    expected = dict(shards=896, zctas=33791, counties=3233, rows=46968,
                    multiple_counties=10194, two_counties_5pct=7690,
                    multiple_states=137, two_states_5pct=90)
    if dict(counts) != expected:
        raise ValueError("Snapshot counts changed. Review the inputs and README.")
    return dict(sorted(data.items()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare without writing")
    args = parser.parse_args()
    data = load()
    csv_text = io.StringIO(newline="")
    writer = csv.writer(csv_text, lineterminator="\n")
    writer.writerow(FIELDS)
    for zcta, rows in data.items():
        for row in rows:
            writer.writerow([zcta, row["geoid"], row["name"], row["stateAbbr"], f"{row['share']:.3f}"])
    exports = {
        "data/crosswalk.csv": csv_text.getvalue().encode(),
        "data/crosswalk.json": (json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n").encode(),
    }
    exports["SHA256SUMS"] = "".join(
        f"{hashlib.sha256(content).hexdigest()}  {path}\n" for path, content in exports.items()
    ).encode()
    for path, content in exports.items():
        target = ROOT / path
        if args.check:
            if target.read_bytes() != content:
                raise ValueError(f"{path} differs from rebuilt output")
        else:
            target.parent.mkdir(exist_ok=True)
            target.write_bytes(content)


if __name__ == "__main__":
    main()
