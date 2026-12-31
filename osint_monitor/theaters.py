"""The third test: a sign built from Iran's false alarms, tried on other wars.

`staff_out` matches reports that a government moves diplomats, embassy staff
or dependents out. The rules are fixed in docs/PROTOCOL.md: an alarm level that
rings at most once a year on days before a theater's first opening, and a hit
if a reading published in the week before an opening reaches it.
"""

from __future__ import annotations

import csv
import gzip
import re
from datetime import date, datetime, timedelta
from pathlib import Path
from statistics import median
from typing import NamedTuple

from .strike_watch import spans
from .warning import MIN_FILE_SHARE, parse_time, published

EDGE = r"(?:^|$|[-_/+.\d])"
OFFICIAL = re.compile(EDGE + r"(?:us|u-s|american?|americans|pentagon|trump|biden|washington|"
                      r"state-department|israel|israeli|uk|british|embassy|consulate|diplomats?)"
                      + EDGE)
STAFF = re.compile(r"embass|consulate|diplomat|non-?-?essential|nonemergency|non-emergency|"
                   r"personnel|staff|dependents|families")
LEAVING = re.compile(r"evacuat|depart|withdraw|leave|leaving|pull|reduc|order|clos(?:e|ing|ure)")

# Theaters, and the UTC time each scored opening began.
OPENINGS: dict[str, tuple[tuple[str, ...], tuple[tuple[str, str], ...]]] = {
    "Iran": (("iran",), (("June 2025", "2025-06-12T23:45Z"),
                         ("February 2026", "2026-02-28T06:15Z"))),
    "Ukraine": (("ukraine",), (("February 2022", "2022-02-24T03:00Z"),)),
    "Lebanon": (("lebanon",), (("September 2024", "2024-09-23T03:30Z"),)),
    "Venezuela": (("venezuela",), (("January 2026", "2026-01-03T06:00Z"),)),
    "Cuba": (("cuba",), (("December 2026", "2026-12-28T05:00Z"),)),
    "Pakistan": (("pakistan",), (("February 2019", "2019-02-25T22:00Z"),
                                 ("May 2025", "2025-05-06T19:35Z"))),
    "Yemen": (("yemen",), (("January 2024", "2024-01-11T23:00Z"),
                           ("March 2025", "2025-03-15T17:00Z"))),
    "Azerbaijan and Armenia": (("azerbaijan", "armenia"),
                               (("September 2020", "2020-09-27T04:00Z"),)),
    "Taiwan": (("taiwan",), ()), "South Korea": (("south_korea",), ()),
    "Ethiopia": (("ethiopia",), ()),
}


def staff_out(url: str) -> bool:
    """True if the article's URL reports official staff leaving or a mission closing."""
    path = url.partition("//")[2].partition("/")[2].lower()
    return bool(OFFICIAL.search(path) and STAFF.search(path) and LEAVING.search(path))


class Result(NamedTuple):
    theater: str
    opening: str
    week: bool
    month: bool
    episodes: int


def shares(path: Path) -> dict[str, dict[date, tuple[int, int]]]:
    """Articles and matches per theater and day, without truncated files."""
    counts: dict[str, dict[date, tuple[int, int]]] = {}
    size: dict[date, int] = {}
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            day = date.fromisoformat(r["day"])
            size[day] = int(r["events_all"])
            counts.setdefault(r["theater"], {})[day] = (int(r["articles"]), int(r["staff_out"]))
    whole = {d for d in size if size[d] >= MIN_FILE_SHARE * median(
        size[x] for i in range(-14, 15) if (x := d + timedelta(days=i)) in size)}
    return {k: {d: v for d, v in days.items() if d in whole} for k, days in counts.items()}


def score_theaters(path: Path) -> list[Result]:
    counts = shares(path)
    out = []
    for theater, (keys, openings) in OPENINGS.items():
        level: dict[date, float] = {}
        for day in sorted(counts[keys[0]]):
            window = [d for i in range(3) if (d := day - timedelta(days=i)) in counts[keys[0]]]
            if len(window) >= 2:
                total = sum(counts[k][d][0] for d in window for k in keys)
                found = sum(counts[k][d][1] for d in window for k in keys)
                level[day] = 100 * found / max(total, 1)
        starts = [(name, parse_time(t)) for name, t in openings]
        past = [d for d in level if not starts or published(d) < starts[0][1]]
        bar = float("inf")
        for candidate in sorted({level[d] for d in past}, reverse=True):
            if len(spans([d for d in past if level[d] >= candidate])) > len(past) / 365.25:
                break
            bar = candidate
        rang = [d for d in level if level[d] >= bar]
        episodes = len(spans(rang))

        def hit(start: datetime, days: int, rang: list[date] = rang) -> bool:
            return any(published(d) < start <= published(d) + timedelta(days=days) for d in rang)
        out += [Result(theater, name, hit(t, 7), hit(t, 30), episodes) for name, t in starts]
        if not starts:
            out.append(Result(theater, "", False, False, episodes))
    return out


def theater_table(path: Path) -> list[str]:
    """Markdown rows for docs/BACKTEST.md."""
    lines = ["| Theater | Opening | Rang in the week before | In the month before | "
             "Alarms, 2018 to 2026 |", "|---|---|---|---|---|"]
    for r in score_theaters(path):
        cells = (("yes" if r.week else "no", "yes" if r.month else "no") if r.opening
                 else ("-", "-"))
        lines.append(f"| {r.theater} | {r.opening or 'none'} | {cells[0]} | {cells[1]} | "
                     f"{r.episodes} |")
    return lines
