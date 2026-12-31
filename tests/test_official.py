"""Tests for official notices and regional-language coverage (no network)."""

from datetime import datetime, timedelta, timezone

import pytest

from osint_monitor.analyzer import load_articles
from osint_monitor.brief import official_context
from osint_monitor.collector import connect, save
from osint_monitor.http import FetchError, Response
from osint_monitor.official import (
    UK_ADVICE,
    US_ADVISORIES,
    collect_notices,
    departure_phrase,
)
from osint_monitor.official import official_lines as lines_for
from osint_monitor.regional import regional_lines, regional_summary

NOW = datetime(2026, 12, 31, 18, tzinfo=timezone.utc)

US_FEED = b"""<rss version="2.0"><channel>
<item><title>Israel - Level 3: Reconsider Travel</title><link>https://travel.state.gov/isr</link>
<pubDate>Tue, 29 Dec 2026 00:00:00 GMT</pubDate><description>&lt;p&gt;On December 29, the Department
authorized the voluntary departure of non-emergency government
personnel.&lt;/p&gt;</description></item>
<item><title>Iraq - Level 4: Do Not Travel</title><link>https://travel.state.gov/irq</link>
<pubDate>Fri, 23 Oct 2026 00:00:00 GMT</pubDate><description>Do not travel.</description></item>
<item><title>Cuba - Level 3: Reconsider Travel</title><link>https://travel.state.gov/cub</link>
<pubDate>Mon, 28 Dec 2026 00:00:00 GMT</pubDate><description>Unrest.</description></item>
</channel></rss>"""
UK_FEED = b"""<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Qatar travel advice</title>
<updated>2026-12-30T10:00:00Z</updated><link href="https://www.gov.uk/qatar"/>
<summary>Updated health information.</summary></entry></feed>"""


def fake_fetch(url):
    if url == US_ADVISORIES:
        return Response(US_FEED, "")
    if url == UK_ADVICE.format(slug="qatar"):
        return Response(UK_FEED, "")
    raise FetchError("HTTP 503")


def test_departure_notice_leads_and_other_countries_are_left_out():
    notices, failed = collect_notices(fake_fetch)
    assert [n.subject.split(" - ")[0] for n in notices] == ["Qatar", "Israel", "Iraq"]
    assert [bool(n.departure) for n in notices] == [False, True, False]
    assert len(failed) == 11                       # IAEA and ten of the UK pages
    text = "\n".join(lines_for(notices, failed, NOW))
    assert "New departure language in the last 14 days: Israel" in text
    assert text.index("Israel") < text.index("Qatar") and "Iraq -" not in text   # Oct is old
    context = official_context((notices, failed), NOW)
    assert [bool(n.departure) for n in context["rows"]] == [True, False]


def test_standing_order_is_reported_whatever_its_age():
    """The October 2026 order for Saudi Arabia was missed by the first version."""
    notices, _ = collect_notices(fake_fetch)
    later = NOW + timedelta(days=90)
    text = "\n".join(lines_for(notices, [], later))
    assert "No new departure language" in text
    assert "Still standing from before: Israel (2026-12-29)" in text


def test_a_run_that_read_nothing_does_not_say_all_is_quiet():
    def broken(url):
        raise FetchError("HTTP 503")
    text = "\n".join(lines_for(*collect_notices(broken), NOW))
    assert "No notice could be read" in text and "No new departure" not in text


@pytest.mark.parametrize("text, expected", [
    ("On October 23, 2026, the Department of State ordered non-emergency U.S. government "
     "employees and U.S. government employee family members to leave Saudi Arabia due to "
     "safety risks.", True),
    ("the Department authorised the departure of non-essential staff", True),
    ("The UK has withdrawn staff from Tehran", True),
    ("The Embassy in Beirut has suspended operations", True),
    ("ordered the departure of non-emergency U.S. government personnel", True),
    ("U.S. citizens should depart now", True),
    ("The British Embassy in Tehran is temporarily closed", True),
    ("Updated information about departure tax and visas", False),
    ("Update on demonstrations and access to Beirut airport", False),
])
def test_departure_language(text, expected):
    assert bool(departure_phrase(text)) is expected


def article(i, source, title, hours, origin):
    at = (NOW - timedelta(hours=hours)).isoformat()
    return {"id": str(i), "source": source, "title": title, "summary": "",
            "link": f"https://x/{i}", "published": at, "collected": at, "origin": origin}


def test_regional_articles_are_counted_apart_from_the_english_panel():
    conn = connect(":memory:")
    iran_he = "\u05e9\u05e8 \u05d4\u05d7\u05d5\u05e5 \u05d4\u05d0\u05d9\u05e8\u05d0\u05e0\u05d9"
    save(conn, [
        article(1, "Ynet", iran_he, 2, "regional"),       # "the Iranian foreign minister"
        article(2, "Ynet", "\u05de\u05d6\u05d2 \u05d4\u05d0\u05d5\u05d5\u05d9\u05e8", 3,
                "regional"),                              # "the weather"
        article(3, "Ynet", iran_he + " 2", 60, "regional"),
        article(4, "Haaretz", "Iran talks", 2, "rss"),
    ])
    assert [a["source"] for a in load_articles(conn, 7, NOW)] == ["Haaretz"]
    (view,) = regional_summary(conn, NOW)
    assert (view.recent_iran, view.recent_all, view.earlier_iran) == (1, 2, 1)
    assert "1 of 2" in "\n".join(regional_lines([view]))
    assert regional_lines([]) == []
