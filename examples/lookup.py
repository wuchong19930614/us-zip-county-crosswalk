"""Print all county matches for one five-digit Census ZCTA."""
import json
import re
import sys
from pathlib import Path

zcta = sys.argv[1] if len(sys.argv) == 2 else ""
if not re.fullmatch("[0-9]{5}", zcta):
    sys.exit("Usage: python3 examples/lookup.py 01011")
path = Path(__file__).resolve().parents[1] / "zip" / f"{zcta[:3]}.json"
rows = json.loads(path.read_text(encoding="utf-8")).get(zcta) if path.exists() else None
if not rows:
    sys.exit(f"No Census ZCTA found for {zcta}")
for row in rows:
    print(f"{row['geoid']}  {row['name']}, {row['stateAbbr']}  {row['share']:.1%}")
