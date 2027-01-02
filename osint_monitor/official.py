"""Official notices: acts by governments, read at the source.

A departure order was public before the wars of June 2025 and February 2026, and a
staff withdrawal hours before the war of January 2027. The media measure sees
it only through coverage, so this module reads the notices themselves: the US
State Department's advisories, the UK's travel advice and the IAEA's news feed.
Nothing here is scored. A notice is a fact with a date and a link.
"""

from __future__ import annotations

import logging
import re
from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import feedparser

from . import http
from .collector import clean_text, parse_date
from .report import md_cell, md_link

log = logging.getLogger(__name__)

US_ADVISORIES = "https://travel.state.gov/_res/rss/TAsTWs.xml"
UK_ADVICE = "https://www.gov.uk/foreign-travel-advice/{slug}.atom"
IAEA_NEWS = "https://www.iaea.org/feeds/topnews"
COUNTRIES = ("Israel", "Iran", "Iraq", "Lebanon", "Jordan", "Kuwait", "Bahrain", "Qatar",
             "United Arab Emirates", "Saudi Arabia", "Oman")
RECENT = timedelta(days=14)
# Phrases for staff or citizens leaving. The match is wide on purpose: a miss
# here reads as "all quiet", while a false hit costs a reader one click. It also
# fires on an order being lifted, so a hit means "read this", not "evacuation".
DEPARTURE = re.compile(
    r"\b(?:order|authori[sz]|direct|advis)\w*\b[^.]{0,160}\b(?:leave|depart(?:ure)?)\b"
    r"|\bdeparture of (?:all )?non-?(?:emergency|essential)"
    r"|\b(?:should|must|to) (?:leave|depart)\b[^.]{0,40}\b(?:now|immediately)\b"
    r"|\b(?:leave|depart) (?:now|immediately|while)\b"
    r"|\b(?:withdrawn|withdrew|evacuated)\b[^.]{0,60}\b(?:staff|dependants|personnel)"
    r"|\b(?:staff|embassy)\b[^.]{0,40}\b(?:withdrawn|evacuated|temporarily closed)"
    r"|\bembassy\b[^.]{0,60}\bsuspended operations", re.IGNORECASE)


def departure_phrase(text: str) -> str:
    """The sentence with departure language, or "" when there is none."""
    # The dots in "U.S." would otherwise end the sentence in the wrong place.
    text = re.sub(r"\bU\.\s?S\.", "US", text)
    hit = DEPARTURE.search(text)
    if not hit:
        return ""
    start = text.rfind(".", 0, hit.start()) + 1
    end = text.find(".", hit.end())
    return text[start:end + 1 if end >= 0 else len(text)].strip()


Fetch = Callable[[str], http.Response]


@dataclass(frozen=True)
class Notice:
    issuer: str
    subject: str
    updated: str        # ISO timestamp, UTC
    text: str
    link: str
    departure: str      # the sentence about staff or citizens leaving, or ""


def parse(issuer: str, body: bytes) -> list[Notice]:
    """The notices in one feed. Undated entries are dropped."""
    out = []
    for e in feedparser.parse(body).entries:
        stamp = parse_date(e)
        text = clean_text(e.get("summary", ""))
        title = clean_text(e.get("title", "")).removesuffix(" travel advice")
        if stamp:
            out.append(Notice(issuer, title, stamp, text, e.get("link", ""),
                              departure_phrase(text)))
    return out


def collect_notices(fetch: Fetch = http.fetch,
                    robots: http.Robots | None = None) -> tuple[list[Notice], list[str]]:
    """Notices on Iran and its region, newest first, and the feeds that failed."""
    feeds = [("US State Department", US_ADVISORIES), ("IAEA", IAEA_NEWS)]
    feeds += [("UK Foreign Office", UK_ADVICE.format(slug=c.lower().replace(" ", "-")))
              for c in COUNTRIES]

    def read(feed: tuple[str, str]) -> list[Notice] | None:
        issuer, url = feed
        try:
            if robots is not None and not robots.allowed(url):
                raise PermissionError("disallowed by robots.txt")
            return parse(issuer, fetch(url).body)
        except Exception as err:   # one failing feed does not stop the others
            log.warning("official notice feed failed: %s: %s", url, err)
            return None

    # Two at a time: most of these feeds are on one host.
    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(read, feeds))
    failed = [f"{issuer} ({url})" for (issuer, url), r in zip(feeds, results) if r is None]
    notices = [n for r in results for n in r or [] if relevant(n)]
    return sorted(notices, key=lambda n: n.updated, reverse=True), failed


def relevant(n: Notice) -> bool:
    if n.issuer == "IAEA":
        return bool(re.search(r"\bIran", f"{n.subject} {n.text}"))
    return n.subject.startswith(COUNTRIES)


def split_notices(notices: Sequence[Notice],
                  now: datetime) -> tuple[list[Notice], list[Notice], list[Notice]]:
    """New departure language, standing departure language, and other recent notices.

    A standing order is listed whatever its age: it is still in force.
    """
    since = (now - RECENT).astimezone(timezone.utc).isoformat()
    recent = [n for n in notices if n.updated >= since]
    return ([n for n in recent if n.departure],
            [n for n in notices if n.departure and n.updated < since],
            [n for n in recent if not n.departure])


def headline_for(notices: Sequence[Notice], now: datetime) -> str:
    """One sentence that never says less than was read."""
    new, standing, _ = split_notices(notices, now)
    if not notices:
        return "No notice could be read on this run."
    first = (f"New departure language in the last 14 days: {', '.join(n.subject for n in new)}."
             if new else "No new departure language in the last 14 days.")
    if standing:
        first += (" Still standing from before: "
                  + ", ".join(f"{n.subject.split(' - ')[0]} ({n.updated[:10]})" for n in standing)
                  + ".")
    return first


OFFICIAL_NOTE = (
    "Read at the source: US travel advisories, UK travel advice, IAEA news. A hit means read it: "
    "the wording can also describe an order being lifted. UK entries show that advice changed, "
    "not what it now says.")


def official_lines(notices: Sequence[Notice], failed: Sequence[str], now: datetime) -> list[str]:
    """Markdown section: departure language first, then what else changed."""
    new, standing, other = split_notices(notices, now)
    lines = ["## Official notices", "", f"**{headline_for(notices, now)}**", "", OFFICIAL_NOTE, ""]
    rows = [*new, *standing, *other]
    if rows:
        lines += ["| Updated | Issuer | Notice | What it says |", "|---|---|---|---|"]
        for n in rows:
            text = n.departure or n.text
            text = text if len(text) <= 240 else text[:237].rsplit(" ", 1)[0] + "..."
            lines.append(f"| {n.updated[:10]} | {n.issuer} | {md_link(n.subject, n.link)} | "
                         f"{md_cell(text) or '-'} |")
        lines.append("")
    if failed:
        lines += [f"Not read on this run: {', '.join(failed)}.", ""]
    return lines
