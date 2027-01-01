"""Turn the per-day files of fetch_aircraft.py into history/us_aircraft.csv.

    python tools/aircraft_table.py DAYS_DIR > history/us_aircraft.csv
"""

import csv
import json
import sys
from pathlib import Path

TANKERS = {"K35R", "K35E", "K35A", "B762", "K46", "DC10"}     # KC-46 is listed as B762
TRANSPORTS = {"C17", "C5", "C5M"}


def row(path: Path) -> list[object]:
    day = json.loads(path.read_text())
    seen = day["us_military"]

    def count(types: set[str], area: str) -> int:
        return sum(kind in types and area in areas for _, kind, areas in seen)
    return [path.stem, count(TANKERS, "middle_east"), count(TRANSPORTS, "middle_east"),
            count(TANKERS, "europe"), len(seen), day["traces"]]


if __name__ == "__main__":
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["day", "tankers_middle_east", "transports_middle_east", "tankers_europe",
                  "us_military_worldwide", "all_aircraft"])
    out.writerows(row(p) for p in sorted(Path(sys.argv[1]).glob("*.json")))
