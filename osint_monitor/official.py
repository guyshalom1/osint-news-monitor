"""Official notices: acts by governments, read at the source.

A departure order was public before both wars with Iran. The media measure sees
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
# The phrases the State Department and the Foreign Office use for a drawdown.
DEPARTURE = re.compile(
    r"order(?:ed|s)?\b[^.]{0,60}\bdepart|authoriz(?:ed|es)\b[^.]{0,60}\bdepart|"
    r"depart(?:ure)? of non-?(?:emergency|essential)|"
    r"\b(?:leave|depart) (?:now|immediately|while)|"
    r"(?:staff|embassy)[^.]{0,40}(?:withdrawn|evacuated|temporarily closed)",
    re.IGNORECASE)

Fetch = Callable[[str], http.Response]


@dataclass(frozen=True)
class Notice:
    issuer: str
    subject: str
    updated: str        # ISO timestamp, UTC
    text: str
    link: str
    departure: bool     # the text speaks of staff or citizens leaving


def parse(issuer: str, body: bytes) -> list[Notice]:
    """The notices in one feed. Undated entries are dropped."""
    out = []
    for e in feedparser.parse(body).entries:
        stamp = parse_date(e)
        text = clean_text(e.get("summary", ""))
        title = clean_text(e.get("title", "")).removesuffix(" travel advice")
        if stamp:
            out.append(Notice(issuer, title, stamp, text, e.get("link", ""),
                              bool(DEPARTURE.search(text))))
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


def official_lines(notices: Sequence[Notice], failed: Sequence[str], now: datetime) -> list[str]:
    """Markdown section: what changed in two weeks, departure language first."""
    since = (now - RECENT).astimezone(timezone.utc).isoformat()
    recent = [n for n in notices if n.updated >= since]
    leaving = [n for n in recent if n.departure]
    lines = ["## Official notices", "",
             "Read at the source: US travel advisories, UK travel advice, IAEA news. A departure "
             "order was public before both wars, and also before the January 2026 crisis.", ""]
    if leaving:
        lines.append(f"**Departure language in {len(leaving)} notice"
                     f"{'s' if len(leaving) > 1 else ''} updated in the last 14 days:**")
    elif notices:
        lines.append("**No notice updated in the last 14 days speaks of staff or citizens "
                     "leaving.**")
    else:
        lines.append("**No notice could be read on this run.**")
    lines.append("")
    if recent:
        lines += ["| Updated | Issuer | Notice | What it says |", "|---|---|---|---|"]
        for n in sorted(recent, key=lambda n: not n.departure):
            text = n.text if len(n.text) <= 160 else n.text[:157].rsplit(" ", 1)[0] + "..."
            lines.append(f"| {n.updated[:10]} | {n.issuer} | {md_link(n.subject, n.link)} | "
                         f"{md_cell(text) or '-'} |")
        lines.append("")
    if failed:
        lines += [f"Not read on this run: {', '.join(failed)}.", ""]
    return lines
