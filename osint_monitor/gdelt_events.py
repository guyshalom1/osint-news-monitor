"""Daily Iran coverage counts from the GDELT 1.0 event files.

GDELT publishes one file per day since 2013: every event its parser found in
that day's news, coded with who did what to whom (CAMEO), the tone of the
article and its URL. The files are static, so they can be read for any past
day, which the search API in `gdelt.py` does not allow. The backtest and the
live reading both use this module: past and present are measured the same way.

One article often yields several events. Counts here are distinct article
URLs, not events, so a long article does not weigh more than a short one.
"""

from __future__ import annotations

import csv
import io
import logging
import re
import urllib.request
import zipfile
from collections import Counter
from collections.abc import Iterable, Iterator
from datetime import date, timedelta
from pathlib import Path
from typing import NamedTuple

from . import http

log = logging.getLogger(__name__)

# The same public files as data.gdeltproject.org, served over HTTPS.
FILE_URL = "https://storage.googleapis.com/data.gdeltproject.org/events/{day}.export.CSV.zip"

STRIKERS = {"USA", "ISR"}
MEDIATORS = {"QAT", "OMN", "PAK", "EGY", "TUR", "CHE", "SAU", "IRQ"}
COERCION = {"13", "15", "17"}      # threaten, show of force, coerce
FORCE = {"18", "19", "20"}         # assault, fight, mass violence
TALKS = {"03", "04", "05", "06"}   # intend to cooperate, consult, engage, cooperate
SANCTIONS = "172"                  # administrative sanctions: mostly trade and domestic politics

# Words in an article's URL that report preparation rather than rhetoric.
PREPARATION = re.compile(
    # drawdown: people told to leave
    r"evacuat|ordered-departure|embass(?:y|ies)-(?:staff|personnel|to-close|closes|closed|closure)"
    r"|(?:leave|leaving|depart|departure|withdraws?|pulls?|reduces?)-(?:\w+-){0,4}(?:embass|staff|personnel|iran|israel|iraq|qatar|bahrain)"
    r"|travel-(?:advisory|warning|alert|advice)|shelter-in-place"
    # airspace
    r"|airspace|notam|(?:cancel|suspend|halt|divert)\w*-(?:\w+-){0,3}flights?"
    r"|flights?-(?:\w+-){0,2}(?:cancel|suspend|halt|divert)"
    # forces on the move
    r"|aircraft-carrier|carrier-(?:strike|group)|strike-group|warships?|\bb-?(?:2|52)s?\b|bombers?"
    r"|refuell?ing|tanker-aircraft|aerial-tankers?|thaad|patriot|troops?-|deploy|build-?up|reinforce",
    re.IGNORECASE)


class Event(NamedTuple):
    """The fields used here, out of the 58 in a GDELT row."""

    actor1: str
    actor2: str
    code: str       # full CAMEO code; the first two digits are the root
    tone: float
    place: str      # FIPS country code of the event location
    url: str


class DayCounts(NamedTuple):
    """One row of the daily series. Counts are distinct articles unless noted."""

    day: str
    events_all: int      # every event in the file, any topic: the denominator
    iran_events: int
    iran: int
    coercion: int        # US or Israel threatens, shows force or coerces Iran
    force: int           # US or Israel uses force against Iran
    iran_coercion: int   # the reverse direction: Iran toward the US or Israel
    talks: int           # Iran and the US, Israel or a mediator, either direction
    preparation: int     # articles whose URL reports evacuations, airspace or force moves
    tone: float          # mean article tone; lower is more negative


FIELDS = DayCounts._fields


def parse_rows(lines: Iterable[str]) -> Iterator[Event | None]:
    """Events that involve Iran as an actor or a place; None for every other row."""
    for line in lines:
        c = line.rstrip("\n").split("\t")
        if len(c) < 58:
            continue
        # 7, 17: actor countries (CAMEO). 37, 44, 51: actor and action places (FIPS).
        if "IRN" in (c[7], c[17]) or "IR" in (c[37], c[44], c[51]):
            yield Event(c[7], c[17], c[26], float(c[34] or 0), c[51], c[57])
        else:
            yield None


def count_day(day: str, events: Iterable[Event], events_all: int) -> DayCounts:
    """Reduce one day's Iran events to distinct-article counts."""
    urls: dict[str, set[str]] = {k: set() for k in
                                 ("iran", "coercion", "force", "iran_coercion", "talks",
                                  "preparation")}
    tone: dict[str, float] = {}
    n = 0
    for e in events:
        n += 1
        urls["iran"].add(e.url)
        tone[e.url] = e.tone     # tone belongs to the article, so it repeats per event
        if reports_preparation(e.url):
            urls["preparation"].add(e.url)
        pair, root = {e.actor1, e.actor2}, e.code[:2]
        coercive = root in COERCION and not e.code.startswith(SANCTIONS)
        if e.actor1 in STRIKERS and e.actor2 == "IRN":
            if coercive:
                urls["coercion"].add(e.url)
            if root in FORCE:
                urls["force"].add(e.url)
        if e.actor1 == "IRN" and e.actor2 in STRIKERS and coercive:
            urls["iran_coercion"].add(e.url)
        if "IRN" in pair and pair & (STRIKERS | MEDIATORS) and root in TALKS:
            urls["talks"].add(e.url)
    mean_tone = sum(tone.values()) / len(tone) if tone else 0.0
    return DayCounts(day, events_all, n, len(urls["iran"]), len(urls["coercion"]),
                     len(urls["force"]), len(urls["iran_coercion"]), len(urls["talks"]),
                     len(urls["preparation"]), round(mean_tone, 4))


def reports_preparation(url: str) -> bool:
    """True if the path of an article's URL mentions one of the PREPARATION words."""
    return bool(PREPARATION.search(url.partition("//")[2].partition("/")[2]))


def headline(url: str) -> str:
    """A readable headline from an article URL: its longest path segment."""
    path = url.partition("//")[2].partition("/")[2].partition("?")[0]
    words = re.sub(r"\.\w{2,5}$", "", max(path.split("/"), key=len, default=""))
    words = " ".join(w for w in re.split(r"[-_+]", words)
                     if not re.fullmatch(r"\d{3,}|[0-9a-f]{8,}", w))
    return words[:1].upper() + words[1:]


def preparation_articles(events: Iterable[Event], limit: int = 8) -> list[str]:
    """URLs of the day's preparation articles, one per headline, busiest first.

    GDELT codes a widely covered article into more events, so the number of
    rows is a rough measure of weight.
    """
    weight = Counter(e.url for e in events if reports_preparation(e.url))
    chosen: dict[str, str] = {}
    for url, _ in weight.most_common():
        chosen.setdefault(" ".join(headline(url).lower().split()[:6]), url)
    return list(chosen.values())[:limit]


def read_events(body: bytes) -> tuple[list[Event], int]:
    """Iran events in the raw zip of one day, and the number of events on any topic."""
    total = 0
    events = []
    with zipfile.ZipFile(io.BytesIO(body)) as archive, \
            archive.open(archive.namelist()[0]) as raw:
        for event in parse_rows(io.TextIOWrapper(raw, "utf-8", errors="replace", newline="\n")):
            total += 1
            if event:
                events.append(event)
    return events, total


def read_file(day: str, body: bytes) -> DayCounts:
    """Counts from the raw zip of one day."""
    return count_day(day, *read_events(body))


def load_series(path: str | Path) -> dict[str, DayCounts]:
    """The stored daily series, keyed by ISO day."""
    with Path(path).open(encoding="utf-8", newline="") as f:
        return {r["day"]: DayCounts(
            r["day"], int(r["events_all"]), int(r["iran_events"]), int(r["iran"]),
            int(r["coercion"]), int(r["force"]), int(r["iran_coercion"]), int(r["talks"]),
            int(r["preparation"]), float(r["tone"])) for r in csv.DictReader(f)}


def save_series(path: str | Path, series: dict[str, DayCounts]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(series[d] for d in sorted(series))


def update_series(series: dict[str, DayCounts], through: date, max_days: int = 45,
                  opener: http.Opener = urllib.request.urlopen,
                  articles: dict[str, list[str]] | None = None) -> list[str]:
    """Fetch the days missing between the end of the series and `through`.

    A day's file appears the next morning, so a missing newest day is normal
    and is retried on the next run. Returns the days added. If `articles` is
    given, it receives each new day's preparation articles.
    """
    added = []
    day = date.fromisoformat(max(series)) + timedelta(days=1) if series else through
    day = max(day, through - timedelta(days=max_days - 1))
    while day <= through:
        iso = day.isoformat()
        try:
            reply = http.fetch(FILE_URL.format(day=day.strftime("%Y%m%d")), timeout=120,
                               opener=opener)
            events, total = read_events(reply.body)
            series[iso] = count_day(iso, events, total)
            if articles is not None:
                articles[iso] = preparation_articles(events)
            added.append(iso)
            log.info("GDELT events %s: %d articles on Iran", iso, series[iso].iran)
        except (http.FetchError, zipfile.BadZipFile) as err:
            log.warning("GDELT events %s not available: %s", iso, err)
        day += timedelta(days=1)
    return added
