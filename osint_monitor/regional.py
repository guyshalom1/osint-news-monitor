"""Coverage in Hebrew, Arabic and Persian, beside the English panel.

Tone lists and name extraction are English only, so this module does one
simple thing: how often headlines and summaries mention Iran, and what the
latest ones say. It feeds no trend and no score.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta

from .models import Article
from .report import md_link
from .sources import LANGUAGE, REGIONAL_KEYWORDS

DAYS = 7


@dataclass(frozen=True)
class LanguageView:
    language: str
    recent_iran: int
    recent_all: int
    earlier_iran: int
    earlier_all: int
    latest: list[Article]


def regional_summary(conn: sqlite3.Connection, now: datetime) -> list[LanguageView]:
    """One view per language that has articles in the last week."""
    rows = conn.execute(
        "SELECT source, title, summary, link, published FROM articles WHERE origin = 'regional' "
        "AND published >= ? AND published <= ? ORDER BY published DESC, rowid",
        ((now - timedelta(days=DAYS)).isoformat(), (now + timedelta(hours=1)).isoformat()),
    ).fetchall()
    day_ago = (now - timedelta(hours=24)).isoformat()
    views = []
    for language, words in REGIONAL_KEYWORDS.items():
        pool: list[Article] = [
            {"source": s, "title": t, "summary": m or "", "link": u or "", "published": p}
            for s, t, m, u, p in rows if LANGUAGE.get(s) == language]
        if not pool:
            continue
        iran = [a for a in pool if any(w in f"{a['title']} {a['summary']}" for w in words)]
        titles: dict[str, Article] = {}
        for a in iran:
            titles.setdefault(a["title"], a)
        views.append(LanguageView(
            language,
            sum(a["published"] >= day_ago for a in iran),
            sum(a["published"] >= day_ago for a in pool),
            sum(a["published"] < day_ago for a in iran),
            sum(a["published"] < day_ago for a in pool),
            list(titles.values())[:3]))
    return views


def regional_lines(views: Sequence[LanguageView]) -> list[str]:
    """Markdown section, or nothing when no regional article was collected."""
    if not views:
        return []
    lines = ["## In the region's languages", "",
             "| Language | Iran in headlines, last 24 hours | Six days before |", "|---|---|---|"]
    lines += [f"| {v.language} | {v.recent_iran} of {v.recent_all} | "
              f"{v.earlier_iran} of {v.earlier_all} |" for v in views]
    lines += ["", "Shown as is, not part of any trend or score.", ""]
    for v in views:
        lines += [f"- {v.language}, {a['source']}: {md_link(a['title'], a['link'])}"
                  for a in v.latest]
    return [*lines, ""]
