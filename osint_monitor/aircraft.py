"""US military aircraft before the wars with Iran (rules in docs/SOURCE_MAP.md).

Daily counts from the public adsb.lol archive. A count rings when it is higher than on every
one of the last 91 peacetime days that are at least two weeks old. The first test used
Wednesdays only, with 13 of them as the baseline; it is kept so its result can be rebuilt.
"""

from __future__ import annotations

import csv
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path

import matplotlib.pyplot as plt

from .backtest import LAST_SCORED, LATER_WARS, ROUND_OPENERS, WARS
from .report import GRID, INK, MUTED, SURFACE
from .warning import COOLDOWN, campaigns, load_ledger, published

BASE_DAYS, BASE_WEEKS = 91, 13
GAP = timedelta(days=7)             # alarm days this close are one episode
WEEK, FORTNIGHT = timedelta(days=7), timedelta(days=14)
CRISES = ("N06", "N07", "N08")
MEASURES = {
    "tankers_middle_east": "US tankers in the Middle East",
    "transports_middle_east": "US heavy transports in the Middle East",
    "tankers_europe": "US tankers in Europe",
}


@dataclass(frozen=True)
class AircraftResult:
    name: str
    counts: dict[date, int]
    bar: dict[date, int]                       # the highest count in the baseline
    scored: list[date]
    episodes: list[list[date]]                 # alarm days, grouped
    false_alarms: list[list[date]]             # no war within 14 days, even too late to use
    before: dict[str, tuple[bool, bool] | None]   # rang within 7 days, 14; None: not scored
    luck: float                                # share of days with a false alarm in the last 14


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


def bars(counts: Mapping[date, int], wars: Sequence[tuple[date, date]],
         size: int) -> dict[date, int]:
    """For each day, the highest of the last `size` peacetime counts at least two weeks older."""
    newest = sorted(counts, reverse=True)
    out = {}
    for d in counts:
        base = [counts[p] for p in newest
                if d - p >= FORTNIGHT and at_peace(p, d, wars)][:size]
        if len(base) == size:
            out[d] = max(base)
    return out


def known_before(day: date, start: datetime, horizon: timedelta) -> bool:
    return published(day) < start <= published(day) + horizon


def group(days: Sequence[date]) -> list[list[date]]:
    episodes: list[list[date]] = []
    for d in days:
        if episodes and d - episodes[-1][-1] <= GAP:
            episodes[-1].append(d)
        else:
            episodes.append([d])
    return episodes


def score_aircraft(history: Path, weekly: bool = False) -> list[AircraftResult]:
    ledger = load_ledger(history / "events.csv")
    wars = campaigns(ledger)
    starts = {e.id: e.start for e in ledger}
    openers = [starts[i] for i in ROUND_OPENERS]
    table = load_counts(history / "us_aircraft.csv")
    results = []
    for key, name in MEASURES.items():
        counts = {d: n for d, n in table[key].items()
                  if not weekly or d.weekday() == 2}
        bar = bars(counts, wars, BASE_WEEKS if weekly else BASE_DAYS)
        scored = [d for d in sorted(bar) if d <= LAST_SCORED and at_peace(d, d, wars)]
        loud = [d for d in scored if counts[d] > bar[d]]
        episodes = group(loud)
        false = [e for e in episodes
                 if not any(d <= s.date() and s <= published(d) + FORTNIGHT
                            for d in e for s in openers)]
        false_days = [d for e in false for d in e]
        before: dict[str, tuple[bool, bool] | None] = {}
        for i in (*ROUND_OPENERS, *CRISES):
            seen = any(known_before(d, starts[i], FORTNIGHT) for d in scored)
            before[i] = (any(known_before(d, starts[i], WEEK) for d in loud),
                         any(known_before(d, starts[i], FORTNIGHT) for d in loud)) if seen else None
        for i in LATER_WARS:        # shown, not scored: read on every day there is data for
            days = [d for d in bar if known_before(d, starts[i], FORTNIGHT)]
            over = [d for d in days if counts[d] > bar[d]]
            before[i] = (any(known_before(d, starts[i], WEEK) for d in over),
                         bool(over)) if days else None
        luck = sum(any(timedelta(0) < d - f <= FORTNIGHT for f in false_days) for d in scored)
        results.append(AircraftResult(name, counts, bar, scored, episodes, false, before,
                                      luck / len(scored)))
    return results


def aircraft_table(results: Sequence[AircraftResult]) -> list[str]:
    def mark(rang: tuple[bool, bool] | None) -> str:
        if rang is None:
            return "not scored"
        return "**7 days**" if rang[0] else "**14 days**" if rang[1] else "silent"
    lines = ["| Measure | Before June 2025 | Before Feb 2026 | Before Jan 2027, not scored | "
             "May 2025 crisis | Jan 2026 crisis | Apr 2026 crisis | "
             "Episodes with no war within 14 days | Lucky hit |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        cells = [mark(r.before[i]) for i in (*ROUND_OPENERS, *LATER_WARS, *CRISES)]
        lines.append(f"| {r.name} | {' | '.join(cells)} | {len(r.false_alarms)} of "
                     f"{len(r.episodes)} | {100 * r.luck:.0f}% |")
    return lines


def make_aircraft_chart(results: Sequence[AircraftResult], history: Path, path: Path) -> None:
    """Daily counts, the alarm bar, and the wars."""
    wars = [(a, b) for a, b in campaigns(load_ledger(history / "events.csv"))
            if a >= date(2025, 1, 1)]
    starts = [e.start.date() for e in load_ledger(history / "events.csv") if e.id in WARS]
    fig, axes = plt.subplots(len(results), 1, figsize=(11.5, 8.5), sharex=True)
    fig.patch.set_facecolor(SURFACE)
    for ax, r in zip(axes, results):
        ax.set_facecolor(SURFACE)
        ax.axvspan(LAST_SCORED, max(r.counts), color="#efeee9", linewidth=0, zorder=0)
        for a, b in wars:
            b = min(b, max(r.counts) + timedelta(days=3))
            ax.axvspan(a, max(b, a + timedelta(days=2)), color="#c0392b", alpha=0.13, linewidth=0)
        for start in starts:
            ax.axvline(start, color="#c0392b", linewidth=1.6)
        days = sorted(r.counts)
        ax.plot(days, [r.counts[d] for d in days], color=INK, linewidth=0.9)
        ax.step(sorted(r.bar), [r.bar[d] for d in sorted(r.bar)], where="mid", color=MUTED,
                linewidth=1, linestyle="--")
        for episode in r.episodes:
            color = "#2a78d6" if episode in r.false_alarms else "#c0392b"
            ax.scatter(episode, [r.counts[d] for d in episode], s=30, zorder=3, color=color)
        ax.set_title(r.name + ", aircraft seen per day", loc="left", fontsize=11, color=INK)
        ax.set_ylim(0)
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(length=0, colors=MUTED)
    fig.text(0.012, 0.012, "Red line: a war opens. Shaded: war or strikes on Iran. Dashed: "
             "highest of the last 91 peacetime days. Gray: not scored. Red dot: alarm within "
             "14 days before a war.\nBlue dot: alarm, no war followed. Alarms are not scored "
             "during wars or the 14 days after. "
             f"Data: adsb.lol (ODbL), to {max(results[0].counts)}. "
             "Aircraft can switch their transponders off.", fontsize=8.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)
