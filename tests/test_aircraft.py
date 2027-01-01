from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from osint_monitor.aircraft import bars, group, known_before, score_aircraft

HISTORY = Path(__file__).parent.parent / "history"
DAY = timedelta(days=1)
START = date(2025, 1, 1)


def test_the_bar_skips_the_last_two_weeks_and_wars():
    counts = {START + i * DAY: 1 for i in range(60)}
    counts[START + 20 * DAY] = 50       # in a war
    counts[START + 45 * DAY] = 9        # too recent for day 50, old enough for day 59
    war = (START + 20 * DAY, START + 20 * DAY)
    bar = bars(counts, [war], 10)
    assert bar[START + 50 * DAY] == 1
    assert bar[START + 59 * DAY] == 9


def test_no_bar_without_a_full_baseline():
    counts = {START + i * DAY: 1 for i in range(30)}
    assert min(bars(counts, [], 10)) == START + 23 * DAY


def test_close_alarm_days_are_one_episode():
    days = [START, START + 7 * DAY, START + 15 * DAY]
    assert group(days) == [days[:2], days[2:]]


def test_a_count_published_after_the_war_began_is_not_a_warning():
    war = datetime(2026, 2, 28, 6, 15, tzinfo=timezone.utc)
    assert not known_before(date(2026, 2, 27), war, 7 * DAY)
    assert known_before(date(2026, 2, 26), war, 7 * DAY)


def test_published_results():
    """The numbers in docs/SOURCE_MAP.md."""
    weekly = score_aircraft(HISTORY, weekly=True)
    daily = score_aircraft(HISTORY)
    assert [r.before["S07"] for r in weekly] == [(False, False)] * 3
    assert [r.before["S09"] for r in weekly] == [(False, True)] * 3
    assert [r.before["S07"] for r in daily] == [(False, False)] * 3
    assert [r.before["S09"] for r in daily] == [(False, True), (True, True), (True, True)]
    assert [(len(r.false_alarms), len(r.episodes)) for r in daily] == [(6, 8), (3, 4), (2, 3)]
    assert [r.before["N08"] for r in daily] == [None] * 3      # two weeks after a war
    europe = daily[2]
    assert (europe.counts[date(2026, 2, 18)], europe.bar[date(2026, 2, 18)]) == (33, 13)
