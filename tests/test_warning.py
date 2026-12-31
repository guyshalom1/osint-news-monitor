"""Tests for the strike-warning reading and its backtest, on made-up series.

The tests that matter most guard against leakage: a reading must not change
when later days, or the strike itself, are added to the data.
"""

import io
import random
import zipfile
from datetime import date, datetime, timedelta, timezone

import numpy as np

from osint_monitor.backtest import (
    alarms,
    at_risk,
    auc,
    exact_interval,
    followed,
    peak_before,
    shift_test,
)
from osint_monitor.gdelt_events import (
    DayCounts,
    count_day,
    load_series,
    parse_rows,
    read_file,
    save_series,
    update_series,
)
from osint_monitor.warning import (
    LedgerEvent,
    campaigns,
    load_ledger,
    onsets,
    percentile,
    readings,
    robust_z,
    valid_days,
)

START = date(2024, 1, 1)


def day(n):
    return START + timedelta(days=n)


def row(n, attention=2000, coercion=20, talks=60, tone=-3.0, events_all=100_000):
    return DayCounts(day(n).isoformat(), events_all, attention, 500, coercion, 5, 5, talks,
                     10, tone)


def noisy(n_days, seed=1, bumps=()):
    """A quiet series with day-to-day noise and optional tense days."""
    rng = random.Random(seed)
    return {day(n).isoformat(): row(
        n, attention=rng.randint(1800, 2200) + (4000 if n in bumps else 0),
        coercion=rng.randint(15, 25) + (60 if n in bumps else 0),
        talks=rng.randint(50, 70), tone=-3 - rng.random() - (3 if n in bumps else 0),
    ) for n in range(n_days)}


def strike(n, hour=12, days=0, onset=True, kind="strike"):
    start = datetime(*day(n).timetuple()[:3], hour, tzinfo=timezone.utc)
    return LedgerEvent(f"{kind}-{n}", kind, "x", start, start + timedelta(days=days), onset)


# --- reading the GDELT files -------------------------------------------------------

def gdelt_line(actor1="", actor2="", code="010", tone="-2.0", place="US", url="http://a"):
    c = [""] * 58
    c[7], c[17], c[26], c[28], c[34], c[51], c[57] = (
        actor1, actor2, code, code[:2], tone, place, url)
    return "\t".join(c)


def test_only_events_involving_iran_are_kept():
    lines = [gdelt_line("USA", "IRN"), gdelt_line("USA", "FRA"), gdelt_line(place="IR")]
    assert [e is not None for e in parse_rows(lines)] == [True, False, True]


def test_an_article_counts_once_however_many_events_it_yields():
    events = list(parse_rows([gdelt_line("USA", "IRN", "130", url="http://a")] * 9
                             + [gdelt_line("ISR", "IRN", "150", url="http://b")]))
    counts = count_day("2024-01-01", events, 50)
    assert (counts.iran_events, counts.iran, counts.coercion) == (10, 2, 2)


def test_direction_matters_and_routine_sanctions_are_not_coercion():
    events = list(parse_rows([
        gdelt_line("IRN", "USA", "130", url="http://a"),      # Iran threatens
        gdelt_line("USA", "IRN", "172", url="http://b"),      # administrative sanctions
        gdelt_line("IRN", "QAT", "040", url="http://c"),      # talks with a mediator
        gdelt_line("IRN", "FRA", "040", url="http://d"),      # talks with someone else
        gdelt_line("ISR", "IRN", "190", url="http://e"),      # force
    ]))
    counts = count_day("2024-01-01", events, 5)
    assert (counts.coercion, counts.iran_coercion, counts.talks, counts.force) == (0, 1, 1, 1)


def test_preparation_is_read_from_the_url_text():
    def prepares(path):
        return count_day("d", list(parse_rows([gdelt_line("IRN", url="http://a.com/" + path)])),
                         1).preparation == 1
    assert prepares("us-orders-embassy-staff-to-leave-baghdad")
    assert prepares("lufthansa-suspends-all-tehran-flights")
    assert prepares("second-aircraft-carrier-heads-to-gulf")
    assert not prepares("iran-film-festival-opens")
    assert not prepares("trump-says-iran-must-make-a-deal")


def test_file_and_series_round_trip(tmp_path):
    body = io.BytesIO()
    with zipfile.ZipFile(body, "w") as z:
        z.writestr("x.CSV", "\n".join([gdelt_line("USA", "IRN", "130"), gdelt_line()]) + "\n")
    counts = read_file("2024-01-01", body.getvalue())
    assert (counts.events_all, counts.iran, counts.coercion) == (2, 1, 1)
    save_series(tmp_path / "s.csv", {counts.day: counts})
    assert load_series(tmp_path / "s.csv") == {counts.day: counts}


def test_update_skips_a_day_that_is_not_published_yet():
    import urllib.error

    def opener(request, timeout=0):
        raise urllib.error.HTTPError(request.full_url, 404, "Not Found", {}, None)
    series = noisy(3)
    assert update_series(series, day(3), opener=opener) == []
    assert len(series) == 3          # nothing invented for the missing day


# --- the reading ---------------------------------------------------------------------

def test_reading_never_uses_later_days():
    """Dropping everything after day D must not change the reading for D."""
    full = noisy(200, bumps={150, 151, 152, 160})
    wars = campaigns([strike(155, days=3)])
    cut = {d: r for d, r in full.items() if d <= day(152).isoformat()}
    assert readings(full, wars)[day(152)] == readings(cut, wars)[day(152)]


def test_a_future_strike_does_not_change_todays_reading():
    series = noisy(200)
    assert readings(series, campaigns([strike(190)]))[day(150)] == readings(series, [])[day(150)]


def test_war_days_do_not_raise_the_bar_afterwards():
    war = set(range(100, 160))       # two thirds of the last 90 days
    series = noisy(260, bumps=war | {190, 191, 192})
    wars = campaigns([strike(100, days=59)])
    assert readings(series, wars)[day(192)].index > 2
    assert readings(series, [])[day(192)].index < 1.5    # the war hides the build-up


def test_tense_days_read_high_and_quiet_days_near_zero():
    r = readings(noisy(200, bumps={180, 181, 182}), [])
    assert r[day(182)].index > 2.5 > 1.5 > abs(r[day(170)].index)


def test_reading_is_stamped_when_the_file_is_published():
    r = readings(noisy(150), [])[day(140)]
    assert r.stamp == datetime(*day(141).timetuple()[:3], 7, tzinfo=timezone.utc)


def test_a_truncated_file_is_missing_not_quiet():
    series = noisy(40)
    series[day(20).isoformat()] = row(20, attention=100, events_all=20_000)
    assert day(20) not in valid_days(series) and day(21) in valid_days(series)


def test_robust_z_is_clipped_and_safe_on_a_flat_baseline():
    assert robust_z(1000, [1, 2, 3, 4, 5]) == 5
    assert robust_z(5, [3, 3, 3]) == 0


def test_percentile():
    assert percentile(9, [1, 2, 3, 10]) == 75


# --- ledger and scoring -----------------------------------------------------------------

def test_strikes_less_than_two_weeks_apart_are_one_campaign():
    spans = campaigns([strike(10), strike(20), strike(50), strike(70, kind="near_miss")])
    assert spans == [(day(10), day(20)), (day(50), day(50))]


def test_ledger_round_trip(tmp_path):
    path = tmp_path / "events.csv"
    path.write_text("id,type,label,start_utc,end_utc,is_onset,scored,scale,warning_context,source1_url,"
                    "source2_url\na,strike,A,2024-04-19T00:30:00Z,,yes,yes,limited,ctx,http://1,http://2\n"
                    "b,near_miss,B,2024-10-02,2024-10-20,na,no,,,http://1,\n")
    events = load_ledger(path)
    assert [e.id for e in onsets(events)] == ["a"]
    assert events[0].start.hour == 0 and events[0].start.tzinfo and len(events[0].sources) == 2


def test_a_strike_before_the_file_was_out_is_not_credited():
    r = readings(noisy(150), [])[day(140)]           # known on day 141 at 07:00
    assert not followed(r, [strike(141, hour=3)])    # strike at 03:00, before that
    assert followed(r, [strike(141, hour=12)])
    assert followed(r, [strike(148, hour=6)]) and not followed(r, [strike(149, hour=6)])


def test_reading_published_on_the_morning_of_a_strike_is_scored():
    """Found after the first run: these readings were wrongly left out."""
    r = readings(noisy(150), [])
    assert day(140) in at_risk(r, [strike(141, hour=22)])       # out at 07:00, strike at 22:00
    assert day(140) not in at_risk(r, [strike(141, hour=3)])    # the strike came first


def test_auc_extremes_and_ties():
    labels = np.array([False, False, True, True])
    assert auc(np.array([1.0, 2, 3, 4]), labels) == 1
    assert auc(np.array([1.0, 1, 1, 1]), labels) == 0.5


def test_shift_test_separates_signal_from_noise():
    rng = np.random.default_rng(3)
    labels = np.zeros(1000, dtype=bool)
    for start in (100, 420, 700, 930):
        labels[start:start + 7] = True
    noise = rng.normal(size=1000)
    assert shift_test(noise + 3 * labels, labels).p < 0.01
    assert shift_test(noise, labels).p > 0.05


def test_exact_interval_matches_known_values():
    low, high = exact_interval(4, 8)
    assert abs(low - 0.157) < 0.001 and abs(high - 0.843) < 0.001
    assert exact_interval(0, 5)[0] == 0 and exact_interval(5, 5)[1] == 1


def test_alarms_count_episodes_and_name_misses():
    series = noisy(400, bumps={200, 201, 202, 300, 301, 302})
    strikes = [strike(205), strike(350)]
    r = readings(series, campaigns(strikes))
    days = at_risk(r, strikes)
    result = alarms(r, days, strikes, budget=0.03)
    assert result.caught == ["strike-205"] and result.missed == ["strike-350"]
    assert result.hits == 1 and len(result.episodes) >= 2      # the day-300 bump is a false alarm


def test_peak_before_ignores_what_was_not_yet_known():
    series = noisy(260, bumps={200, 201, 202})
    peak = peak_before(readings(series, []), strike(202, hour=3))
    assert peak is not None and peak.day <= day(200)
