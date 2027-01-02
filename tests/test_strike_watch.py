"""Tests for the strike watch: its wording rules, its log and the frozen results."""

import csv
import dataclasses
from datetime import datetime, timezone
from pathlib import Path

import pytest

from osint_monitor import cli
from osint_monitor.backtest_report import backtest_report
from osint_monitor.gdelt_events import headline, load_series, preparation_articles
from osint_monitor.strike_watch import (
    append_log,
    bottom_line,
    build_watch,
    load_signs,
    past_and_present,
    run_up,
    watch_lines,
)
from osint_monitor.warning import ONGOING, load_ledger, onsets
from osint_monitor.waves import wave_tables

HISTORY = Path(__file__).parent.parent / "history"
NOW = datetime(2026, 12, 31, 12, tzinfo=timezone.utc)
FORBIDDEN = ("probability of a strike", "% chance", "predicts", "imminent", "no strike expected")


@pytest.fixture(scope="module")
def ledger():
    return load_ledger(HISTORY / "events.csv")


@pytest.fixture(scope="module")
def series():
    # Cut at a fixed day, so the numbers below stay true as the series grows.
    return {d: r for d, r in load_series(HISTORY / "iran_daily.csv").items() if d <= "2026-12-30"}


@pytest.fixture(scope="module")
def watch(series, ledger):
    return build_watch(series, ledger, ["https://a.com/us-orders-embassy-staff-to-leave"])


def test_published_track_record_is_reproduced(watch):
    """The numbers quoted in the README and docs/BACKTEST.md."""
    assert (watch.track.episodes, watch.track.before_war) == (60, 2)
    assert (watch.track.quiet_episodes, watch.track.loud_before_war) == (53, 0)
    wars = {c.label: c for c in watch.cases if c.kind == "war"}
    assert round(wars["June 2025 war"].preparation.index, 1) == 3.9
    assert round(wars["2026 war"].preparation.index, 1) == 2.6
    assert all(wars[name].general.index < 0.5 for name in ("June 2025 war", "2026 war"))


def test_the_third_war_is_shown_but_changes_no_scored_number(watch, series, ledger):
    """S39 opened after scoring ended: the frozen counts must be the same without it."""
    before = build_watch(series, [e for e in ledger if e.id != "S39"])
    assert before.track == watch.track
    assert (before.preparation_bar, before.general_bar) == (
        watch.preparation_bar, watch.general_bar)
    third = next(c for c in watch.cases if c.id == "S39")
    assert third.kind == "war" and third.preparation.index < watch.preparation_bar
    assert third.general.index < watch.general_bar
    assert ("January 2027 war", "war, not scored") in [r[:2] for r in past_and_present(watch)]


def test_during_a_war_the_watch_says_so(ledger):
    """An open war has no end in the ledger, and its days never become a baseline."""
    full = {d: r for d, r in load_series(HISTORY / "iran_daily.csv").items()
            if d <= "2027-01-01"}
    war = build_watch(full, ledger)
    assert war.war is not None and war.war.id == "S39" and war.war.end == ONGOING
    assert "opened on 1 January 2027" in bottom_line(war)
    assert past_and_present(war)[-1][:2] == ("Now", "war under way")
    assert not any(phrase in bottom_line(war).lower() for phrase in FORBIDDEN)


def test_what_followed_each_alarm(ledger):
    """The counts quoted in the README and docs/THIRD_WAR.md."""
    full = load_series(HISTORY / "iran_daily.csv")
    tables = wave_tables(full, ledger, build_watch(full, ledger))
    assert "| Reports of preparation | 63 | 3 | 2 of 3" in tables["waves"][2]
    assert [row.split("|")[2].strip() for row in tables["kinds"][2:]] == [
        "3", "9", "5", "3", "43", "**63**"]


def test_no_case_uses_coverage_from_after_it_began(watch, ledger):
    starts = {e.id: e.start for e in ledger}
    assert len(watch.cases) == 15
    for case in watch.cases:
        assert case.preparation.stamp < starts[case.id]


def test_every_statement_follows_the_wording_rules(watch):
    high = dataclasses.replace(watch.preparation, index=5.0)
    loud = dataclasses.replace(watch.general, index=5.0)
    calm = dataclasses.replace(watch.general, index=0.0)
    variants = [watch, dataclasses.replace(watch, preparation=high, general=loud),
                dataclasses.replace(watch, preparation=high, general=calm)]
    texts = [bottom_line(w) for w in variants]
    assert "not reassurance" in texts[0]
    assert "0 were followed by war" in texts[1]
    assert "51 episodes that led to no war" in texts[2]      # the pattern comes with its misses
    for text in [*texts, "\n".join(watch_lines(watch))]:
        assert not any(phrase in text.lower() for phrase in FORBIDDEN)


def test_table_ends_with_now(watch):
    rows = past_and_present(watch)
    assert rows[-1][:2] == ("Now", "open") and rows[0][1] == "war"


def test_log_is_append_only_and_has_one_row_per_day(watch, tmp_path):
    path = tmp_path / "log.csv"
    assert append_log(path, watch, NOW, "1.1.0")
    first = path.read_text()
    assert not append_log(path, watch, NOW, "9.9.9")          # same day: nothing changes
    assert path.read_text() == first
    row = next(csv.DictReader(path.open()))
    assert row["coverage_through"] == "2026-12-30"
    assert row["published_utc"] == "2026-12-31T07:00Z" and row["preparation_high"] == "False"


def test_run_up_leaves_out_a_file_that_was_not_published(series, ledger):
    war_2026 = next(e for e in onsets(ledger) if e.id == "S09")
    points = run_up(series, war_2026.start)     # began 06:15, the file came out at 07:00
    assert points[-1][0] == -2


def test_signs_matrix_is_complete_and_sourced():
    signs = load_signs(HISTORY / "indications.csv")
    assert len(signs) == 70
    for row in signs.values():
        assert row["status"] in ("present", "absent", "in_place", "not_found", "not_searched")
        assert row["status"] != "present" or row["source_url"].startswith("https://")


def test_scored_ledger_rows_have_two_sources(ledger):
    assert all(len(e.sources) == 2 for e in ledger if e.scored == "yes")


def test_headline_from_url():
    assert headline("https://a.com/2026/12/30/us-orders-staff-to-leave-1234567.html?x=1") == (
        "Us orders staff to leave")


def test_preparation_articles_drops_copies_of_one_headline():
    from osint_monitor.gdelt_events import Event
    path = "us-orders-embassy-staff-to-leave-baghdad"
    events = [Event("USA", "IRN", "010", 0, "", f"https://{site}/{path}") for site in "abb"]
    events.append(Event("USA", "IRN", "010", 0, "", "https://c/oil-prices-rise-again"))
    assert preparation_articles(events) == [f"https://b/{path}"]


def test_backtest_report_fills_the_marked_blocks(tmp_path):
    page = tmp_path / "BACKTEST.md"
    page.write_text("a\n<!-- results:start -->\nold\n<!-- results:end -->\nb\n")
    table = backtest_report(HISTORY, tmp_path)
    assert "| 1 of 43 |" in table and "| 4 of 60 |" in table
    text = page.read_text()
    assert "old" not in text and "General index" in text and text.endswith("\nb\n")
    assert (tmp_path / "record.png").exists() and (tmp_path / "strike_watch.png").exists()


def test_report_survives_a_missing_history_folder(tmp_path):
    assert cli.strike_watch(tmp_path / "nowhere", tmp_path, NOW) is None
