"""Tests for the source map: the shared rule and the published result."""

import random
from datetime import date, timedelta
from pathlib import Path

import pytest

from osint_monitor.source_map import against_peace, carry, score_sources, smooth, source_tables

HISTORY = Path(__file__).parent.parent / "history"
START = date(2024, 1, 1)


def day(n):
    return START + timedelta(days=n)


def wave(n, bumps=()):
    rng = random.Random(4)
    return {day(i): 10 + rng.random() + (30 if i in bumps else 0) for i in range(n)}


def test_score_never_uses_later_days():
    full = wave(200, {150, 151, 152, 170})
    cut = {d: v for d, v in full.items() if d <= day(152)}
    assert against_peace(full, [])[day(152)] == against_peace(cut, [])[day(152)] > 5


def test_war_days_are_left_out_of_the_baseline():
    war = set(range(100, 160))
    x = wave(260, war | {190, 191, 192})
    assert against_peace(x, [(day(100), day(159))])[day(192)] > against_peace(x, [])[day(192)]


def test_smoothing_needs_two_of_three_days():
    assert day(5) not in smooth({day(5): 1.0, day(1): 1.0})
    assert smooth({day(5): 1.0, day(4): 3.0})[day(5)] == 2.0


def test_market_values_are_carried_over_a_weekend_but_not_further():
    x = carry({day(0): 1.0, day(10): 2.0})
    assert x[day(4)] == 1.0 and day(5) not in x and x[day(10)] == 2.0


@pytest.fixture(scope="module")
def result():
    return score_sources(HISTORY)


def test_published_result(result):
    """The numbers quoted in the README and docs/SOURCE_MAP.md."""
    both = [r.name for r in result.sources if r.before["S07"] and r.before["S09"]]
    second = [r.name for r in result.sources if r.before["S09"] and not r.before["S07"]]
    assert len(result.sources) == 13 and both == ["News: official staff leaving"]
    assert second == ["Oil volatility (OVX)", "Shekel, 5-day change"]
    assert sum(bool(r.after["S07"] or r.after["S09"]) for r in result.sources) == 10
    assert sum(bool(r.after["S07"] and r.after["S09"]) for r in result.sources) == 7
    assert result.lucky > 0.05                              # the finding rule was not met
    assert result.families[2][3] == 0                       # three kinds at once: no war followed
    assert result.loudest[-1] == (date(2026, 1, 14), date(2026, 1, 28))


def test_a_gap_in_the_news_files_is_reported_as_partial(result):
    news = next(r for r in result.sources if r.name.startswith("News: volume"))
    assert news.after["S07"] is None and news.after["S09"] is False


def test_missing_history_is_not_reported_as_silence(result):
    gps = next(r for r in result.sources if r.name.startswith("GPS jamming: Iran"))
    assert gps.before["N01"] is None
    assert "1 of 3" in "\n".join(source_tables(result)["sources"])
