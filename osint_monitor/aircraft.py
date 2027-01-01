"""US military aircraft before two wars with Iran (rules in docs/SOURCE_MAP.md).

Weekly counts from the public adsb.lol archive. A count rings when it is higher than on
every one of the last 13 peacetime Wednesdays that are at least two weeks old.
"""

from __future__ import annotations

import csv
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

import matplotlib.pyplot as plt

from .backtest import LAST_SCORED, ROUND_OPENERS
from .report import GRID, INK, MUTED, SURFACE
from .source_map import in_week_before
from .strike_watch import CALLED_OFF
from .warning import COOLDOWN, campaigns, load_ledger

WEEKS = 13
MEASURES = {
    "tankers_middle_east": "US tankers in the Middle East",
    "transports_middle_east": "US heavy transports in the Middle East",
    "tankers_europe": "US tankers in Europe",
}


@dataclass(frozen=True)
class AircraftResult:
    name: str
    counts: dict[date, int]
    bar: dict[date, int]             # the highest count of the 13 baseline Wednesdays
    rang: list[date]                 # scored Wednesdays above the bar
    scored: int
    before: dict[str, bool | None]   # event id: rang in the 7 days before; None: no data
    false_alarms: list[date]


def load_counts(path: Path) -> dict[str, dict[date, int]]:
    out: dict[str, dict[date, int]] = {}
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            day = date.fromisoformat(row.pop("day"))
            for key, value in row.items():
                out.setdefault(key, {})[day] = int(value)
    return out


def at_peace(d: date, seen: date, wars: Sequence[tuple[date, date]]) -> bool:
    return not any(a <= d <= b + COOLDOWN for a, b in wars if a <= seen)


def bars(counts: dict[date, int], wars: Sequence[tuple[date, date]]) -> dict[date, int]:
    """For each Wednesday, the highest of the 13 peacetime ones at least two weeks older."""
    out = {}
    for d in counts:
        base = [n for p, n in sorted(counts.items(), reverse=True)
                if d - p >= timedelta(days=14) and at_peace(p, d, wars)][:WEEKS]
        if len(base) == WEEKS:
            out[d] = max(base)
    return out


def score_aircraft(history: Path) -> list[AircraftResult]:
    ledger = load_ledger(history / "events.csv")
    wars = campaigns(ledger)
    events = {e.id: e for e in ledger}
    table = load_counts(history / "us_aircraft.csv")
    results = []
    for key, name in MEASURES.items():
        counts = table[key]
        bar = bars(counts, wars)
        scored = [d for d in sorted(bar) if at_peace(d, d, wars) and d <= LAST_SCORED]
        rang = [d for d in scored if counts[d] > bar[d]]
        before: dict[str, bool | None] = {}
        for i in (*ROUND_OPENERS, *CALLED_OFF):
            week = [d for d in bar if in_week_before(d, events[i].start)]
            before[i] = any(counts[d] > bar[d] for d in week) if week else None
        openers = [events[i].start for i in ROUND_OPENERS]
        results.append(AircraftResult(
            name, counts, bar, rang, len(scored), before,
            [d for d in rang if not any(in_week_before(d, s) for s in openers)]))
    return results


def aircraft_table(results: Sequence[AircraftResult], history: Path) -> list[str]:
    def mark(value: bool | None) -> str:
        return "no data" if value is None else "**rang**" if value else "silent"
    lines = ["| Measure | Before June 2025 | Before Feb 2026 | May 2025 crisis | Jan 2026 crisis | "
             "Apr 2026 crisis | False alarms, of weeks scored |", "|---|---|---|---|---|---|---|"]
    for r in results:
        cells = [mark(r.before[i]) for i in (*ROUND_OPENERS, "N06", "N07", "N08")]
        lines.append(f"| {r.name} | {' | '.join(cells)} | {len(r.false_alarms)} of {r.scored} |")
    return lines


def make_aircraft_chart(results: Sequence[AircraftResult], history: Path, path: Path) -> None:
    """Weekly counts, the alarm bar, and the two wars."""
    wars = [(a, b) for a, b in campaigns(load_ledger(history / "events.csv"))
            if b >= date(2025, 1, 1)]
    fig, axes = plt.subplots(len(results), 1, figsize=(11.5, 8), sharex=True)
    fig.patch.set_facecolor(SURFACE)
    for ax, r in zip(axes, results):
        ax.set_facecolor(SURFACE)
        for a, b in wars:
            ax.axvspan(a, max(b, a + timedelta(days=3)), color="#c0392b", alpha=0.13, linewidth=0)
        days = sorted(r.counts)
        ax.plot(days, [r.counts[d] for d in days], color=INK, linewidth=1.6)
        bar = sorted(r.bar)
        ax.step(bar, [r.bar[d] for d in bar], where="mid", color=MUTED, linewidth=1,
                linestyle="--")
        ax.scatter(r.rang, [r.counts[d] for d in r.rang], s=46, zorder=3,
                   color=["#2a78d6" if d in r.false_alarms else "#c0392b" for d in r.rang])
        ax.set_title(r.name + " (aircraft seen on a Wednesday)", loc="left", fontsize=11, color=INK)
        ax.set_ylim(0)
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(length=0, colors=MUTED)
    fig.text(0.012, 0.012, "Shaded: war. Dashed: highest of the last 13 peacetime Wednesdays. "
             "Red dot: rang in the week before a war. Blue dot: rang, no war within a week.\n"
             "Data: adsb.lol (ODbL). Aircraft can switch their transponders off.",
             fontsize=8.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)
