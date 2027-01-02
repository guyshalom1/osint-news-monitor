"""Run the frozen backtest and write its results as Markdown and a chart."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path

from .aircraft import aircraft_table, make_aircraft_chart, score_aircraft
from .backtest import (
    WARS,
    alarms,
    arrays,
    auc,
    exact_interval,
    followed,
    scored_days,
    shift_test,
)
from .gdelt_events import DayCounts, load_series
from .source_map import level_table, make_source_chart, measures, score_sources, source_tables
from .strike_watch import build_watch, past_and_present
from .theaters import theater_table
from .warning import (
    COMPONENTS,
    SECOND,
    LedgerEvent,
    campaigns,
    load_ledger,
    onsets,
    readings,
)
from .watch_charts import make_record_chart, make_run_up_chart, make_watch_chart
from .waves import wave_tables


def score_row(name: str, series: dict[str, DayCounts], ledger: Sequence[LedgerEvent],
              components: Sequence[str]) -> str:
    """One line of the results table: every number the protocol asks for."""
    strikes = onsets(ledger)
    r = readings(series, campaigns(ledger), components)
    days = scored_days(r, ledger, strikes)
    test = shift_test(*arrays(r, days, strikes))
    alarm = alarms(r, days, strikes)
    left_out = []
    for one in strikes:
        rest = [e for e in strikes if e is not one]
        left_out.append(auc(*arrays(r, [d for d in days if not followed(r[d], [one])], rest)))
    low, high = exact_interval(len(alarm.caught), len(strikes))
    return (f"| {name} | {test.auc:.2f} | {test.needed:.2f} | {test.p:.2f} | "
            f"{min(left_out):.2f} to {max(left_out):.2f} | "
            f"{len(alarm.caught)} of {len(strikes)} ({100 * low:.0f}% to {100 * high:.0f}%) | "
            f"{alarm.hits} of {len(alarm.episodes)} |")


def fill_blocks(path: Path, blocks: Mapping[str, Sequence[str]]) -> None:
    """Write each block of lines between its markers. A missing page is left alone."""
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8")
    for marker, lines in blocks.items():
        start, end = f"<!-- {marker}:start -->", f"<!-- {marker}:end -->"
        if start in text and end in text:
            text = "\n".join([text.split(start)[0] + start, *lines, end + text.split(end)[1]])
    path.write_text(text, encoding="utf-8")


def backtest_report(history: Path, out: Path) -> str:
    """Write BACKTEST.md and its charts into `out`. Returns the results table."""
    series = load_series(history / "iran_daily.csv")
    ledger = load_ledger(history / "events.csv")
    table = [
        "| Measure | AUC | AUC needed | p | Leaving one strike out | Strikes caught | "
        "Alarms followed by a strike |",
        "|---|---|---|---|---|---|---|",
        score_row("**General index** (primary test)", series, ledger, COMPONENTS),
        *(score_row(f"{c.capitalize()} alone", series, ledger, (c,)) for c in COMPONENTS),
        score_row("**Preparation** (second hypothesis, exploratory)", series, ledger, SECOND),
    ]
    watch = build_watch(series, ledger)
    openers = [e for e in ledger if e.id in WARS]
    cases = ["| Case | What followed | Coverage through | Preparation share | Preparation | "
             "General |", "|---|---|---|---|---|---|"]
    cases += [f"| {label} | {what} | {day} | {share:.1f}% | {prep:+.1f} | {gen:+.1f} |"
              for label, what, day, share, prep, gen in past_and_present(watch)[:-1]]
    out.mkdir(parents=True, exist_ok=True)
    make_record_chart(watch, openers, out / "record.png")
    make_run_up_chart(watch, series, openers, out / "run_up.png")
    make_watch_chart(watch, series, openers, out / "strike_watch.png")

    scores = measures(history, campaigns(load_ledger(history / "events.csv")))
    source_map = score_sources(history, scores=scores)
    make_source_chart(source_map, out / "source_map.png")
    aircraft = score_aircraft(history)
    make_aircraft_chart(aircraft, history, out / "aircraft.png")
    fill_blocks(out / "BACKTEST.md", {"results": table, "cases": cases,
                                      "theaters": theater_table(history / "theaters.csv.gz")})
    fill_blocks(out / "SOURCE_MAP.md", {
        **source_tables(source_map), "levels": level_table(history, scores),
        "aircraft": aircraft_table(aircraft)})
    fill_blocks(out / "THIRD_WAR.md", wave_tables(series, ledger, watch))
    return "\n".join(table + [""] + cases)
