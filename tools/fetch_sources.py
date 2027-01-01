"""Download the public series behind docs/SOURCE_MAP.md and compare with history/sources.csv.

    pip install h3
    python tools/fetch_sources.py 2026-12-01 2026-12-07

Prints every value that differs from the committed file, or that is missing from it.
Committed series were downloaded on 1 January 2027. Prediction-market prices
(history/markets.csv) came the same day from data-api.polymarket.com/v2/prices-history.

Expect differences of up to about 0.3% in iran_networks: IODA averages its points
differently for short and long periods. Wikipedia limits request rates, so it is slow.
"""

from __future__ import annotations

import csv
import gzip
import io
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import h3

AGENT = "osint-news-monitor/1.1 (+https://github.com/guyshalom1/osint-news-monitor)"
COMMITTED = Path(__file__).parent.parent / "history" / "sources.csv"
WIKI = {
    "wiki_iran": [("en", "Iran")],
    "wiki_hardware": [("en", t) for t in (       # renamed pages are summed
        "Northrop_B-2_Spirit", "Northrop_Grumman_B-2_Spirit", "GBU-57A/B_MOP",
        "Boeing_KC-135_Stratotanker", "Fordow_Fuel_Enrichment_Plant",
        "Fordow_Uranium_Enrichment_Plant")],
    "wiki_homefront": [("he", "פיקוד_העורף")],
    "wiki_fa_israel": [("fa", "اسرائیل")],
}
BOXES = {"gps_iran": (24, 38, 44, 60), "gps_israel": (29, 35, 32, 38)}   # lat, lat, lon, lon


def get(url: str) -> str:
    for attempt in range(20):
        try:
            request = urllib.request.Request(
                url, headers={"User-Agent": AGENT, "Accept-Encoding": "gzip"})
            body = urllib.request.urlopen(request, timeout=60).read()
            return (gzip.decompress(body) if body[:2] == b"\x1f\x8b" else body).decode("utf-8")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return ""
            if e.code != 429 and attempt > 3:
                raise
            time.sleep(6)
    raise RuntimeError(f"no answer: {url}")


def fetch(first: date, last: date) -> dict[str, dict[str, float]]:
    out: dict[str, dict[str, float]] = {}

    def put(day: str, key: str, value: float) -> None:
        if first.isoformat() <= day <= last.isoformat():
            out.setdefault(day, {})[key] = value
    for key, pages in WIKI.items():
        views: dict[str, int] = {}
        for lang, title in pages:
            text = get("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/"
                       f"{lang}.wikipedia/all-access/user/{urllib.parse.quote(title, safe='')}"
                       f"/daily/{first:%Y%m%d}/{last:%Y%m%d}")
            for item in json.loads(text)["items"] if text else []:
                day = datetime.strptime(item["timestamp"][:8], "%Y%m%d").date().isoformat()
                views[day] = views.get(day, 0) + item["views"]
            time.sleep(1)
        for day, n in views.items():
            put(day, key, n)
    for key, series in (("brent", "DCOILBRENTEU"), ("ovx", "OVXCLS")):
        text = get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}&cosd={first}")
        for row in csv.DictReader(io.StringIO(text)):
            if row[series] not in ("", "."):
                put(row["observation_date"], key, float(row[series]))
    text = get("https://edge.boi.gov.il/FusionEdgeServer/sdmx/v2/data/dataflow/BOI.STATISTICS/"
               f"EXR/1.0/RER_USD_ILS?startperiod={first}&format=csv")
    for row in csv.DictReader(io.StringIO(text)):
        if row["OBS_VALUE"]:
            put(row["TIME_PERIOD"], "usd_ils", float(row["OBS_VALUE"]))

    def stamp(d: date) -> int:
        return int(datetime(d.year, d.month, d.day, tzinfo=timezone.utc).timestamp())
    networks: dict[str, list[float]] = {}
    start = first
    while start <= last:
        end = min(start + timedelta(days=30), last + timedelta(days=1))
        data = json.loads(get(
            "https://api.ioda.inetintel.cc.gatech.edu/v2/signals/raw/country/IR"
            f"?from={stamp(start)}&until={stamp(end)}&datasource=bgp&maxPoints=3000"))["data"]
        for signal in data[0] if data else []:
            for i, value in enumerate(signal["values"]):
                if value is not None:
                    at = datetime.fromtimestamp(signal["from"] + i * signal["step"], timezone.utc)
                    networks.setdefault(at.date().isoformat(), []).append(value)
        start = end if end > start and end <= last else last + timedelta(days=1)
    for day, values in networks.items():
        put(day, "iran_networks", min(values))
    for row in csv.DictReader(io.StringIO(get("https://gpsjam.org/data/manifest.csv"))):
        if row["suspect"] == "true" or not first.isoformat() <= row["date"] <= last.isoformat():
            continue
        count = {key: [0, 0] for key in BOXES}
        for cell in csv.DictReader(io.StringIO(
                get(f"https://gpsjam.org/data/{row['date']}-h3_4.csv"))):
            lat, lon = h3.cell_to_latlng(cell["hex"])
            good, bad = int(cell["count_good_aircraft"]), int(cell["count_bad_aircraft"])
            for key, (south, north, west, east) in BOXES.items():
                if south <= lat <= north and west <= lon <= east:
                    count[key][0] += bad
                    count[key][1] += good + bad
        for key, (bad, total) in count.items():
            put(row["date"], key + "_bad", bad)
            put(row["date"], key + "_all", total)
    return out


def main() -> None:
    first, last = (date.fromisoformat(a) for a in sys.argv[1:3])
    with COMMITTED.open(encoding="utf-8", newline="") as f:
        committed = {row["day"]: row for row in csv.DictReader(f)}
    checked = different = 0
    for day, values in sorted(fetch(first, last).items()):
        for key, value in values.items():
            old = committed.get(day, {}).get(key, "")
            checked += 1
            if not old or abs(float(old) - value) > 1e-6:
                different += 1
                print(day, key, "committed:", old or "missing", "now:", value)
    print(f"{checked} values checked, {different} different")


if __name__ == "__main__":
    main()
