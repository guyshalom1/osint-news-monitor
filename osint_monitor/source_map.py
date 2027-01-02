"""The source map: 13 open sources under one alarm budget (docs/SOURCE_MAP.md).

For each source: did it ring in the week before each war, how often did it ring
for nothing, and did it react once the war had begun? The last question is the
control. A source that stays silent during a war cannot be blamed for silence
before one.
"""

from __future__ import annotations

import csv
import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from statistics import mean, median

import matplotlib.pyplot as plt

from .backtest import HORIZON, ROUND_OPENERS, WARS, followed, scored_days
from .gdelt_events import load_series
from .report import GRID, INK, MUTED, SURFACE
from .strike_watch import CALLED_OFF, spans
from .theaters import shares
from .warning import (
    BASELINE_DAYS,
    BASELINE_MIN,
    COOLDOWN,
    SECOND,
    LedgerEvent,
    campaigns,
    load_ledger,
    onsets,
    published,
    readings,
    valid_days,
)

ALARMS_A_YEAR = 2
FAMILIES_FROM = date(2023, 2, 1)     # every family has a baseline from here
MIN_AIRCRAFT = 20
Series = dict[date, float]


@dataclass(frozen=True)
class SourceResult:
    name: str
    family: str
    since: date
    level: float
    rang: frozenset[date]
    before: dict[str, bool | None]   # event id: rang in the 7 days before; None: no data
    after: dict[str, bool | None]    # war id: rang on days 1 to 7 of it; None: partial data
    peak: dict[str, int | None]      # war id: percentile of the week before among all weeks
    false_alarms: float              # episodes a year that no war followed
    cover: float                     # share of weeks that contain an alarm


def smooth(raw: Series) -> Series:
    """3-day means, with at least two of the days present."""
    out = {}
    for d in raw:
        window = [raw[x] for i in range(3) if (x := d - timedelta(days=i)) in raw]
        if len(window) >= 2:
            out[d] = mean(window)
    return out


def against_peace(raw: Series, wars: Sequence[tuple[date, date]]) -> Series:
    """Unclipped robust z-score against the last 90 peacetime days, a week back."""
    values = smooth(raw)
    order = sorted(values)
    out = {}
    for i, d in enumerate(order):
        base: list[float] = []
        for past in reversed(order[:i]):
            in_war = any(a <= past <= b + COOLDOWN for a, b in wars if a <= d)
            if d - past > timedelta(days=7) and not in_war:
                base.append(values[past])
                if len(base) == BASELINE_DAYS:
                    break
        if len(base) >= BASELINE_MIN:
            center = median(base)
            spread = 1.4826 * median(abs(b - center) for b in base)
            out[d] = (values[d] - center) / spread if spread else 0.0
    return out


def carry(x: Series, days: int = 4) -> Series:
    """Carry a market value over weekends and holidays, up to `days`."""
    out: Series = {}
    d, last, age = min(x), x[min(x)], 0
    while d <= max(x):
        last, age = (x[d], 0) if d in x else (last, age + 1)
        if age <= days:
            out[d] = last
        d += timedelta(days=1)
    return out


def load_columns(path: Path) -> dict[str, Series]:
    columns: dict[str, Series] = {}
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            day = date.fromisoformat(row.pop("day"))
            for key, value in row.items():
                if value:
                    columns.setdefault(key, {})[day] = float(value)
    return columns


def measures(history: Path, wars: Sequence[tuple[date, date]]) -> dict[str, tuple[str, Series]]:
    """Every source as (family, daily score)."""
    news = load_series(history / "iran_daily.csv")
    general = readings(news, wars)
    counts = shares(history / "theaters.csv.gz")["iran"]
    staff: Series = {}
    for d in counts:
        window = [counts[x] for i in range(3) if (x := d - timedelta(days=i)) in counts]
        if len(window) >= 2:
            staff[d] = 100 * sum(h for _, h in window) / max(1, sum(n for n, _ in window))
    c = load_columns(history / "sources.csv")

    def z(raw: Series) -> Series:
        return against_peace(raw, wars)

    def views(key: str) -> Series:
        return z({d: math.log(v + 1) for d, v in c[key].items()})

    def jamming(key: str) -> Series:
        bad, total = c[key + "_bad"], c[key + "_all"]
        return z({d: 100 * bad[d] / total[d] for d in total if total[d] >= MIN_AIRCRAFT})

    def change(x: Series) -> Series:
        days = sorted(x)
        return z(carry({days[i]: 100 * (x[days[i]] / x[days[i - 5]] - 1)
                        for i in range(5, len(days)) if x[days[i - 5]] > 0}))
    return {
        "News: volume, tone, talks": ("news", {d: r.index for d, r in general.items()}),
        "News: reports of preparation": ("news", z(
            {d: 100 * r.preparation / r.iran for d, r in valid_days(news).items()})),
        "News: official staff leaving": ("news", staff),
        "Wikipedia: Iran": ("wikipedia", views("wiki_iran")),
        "Wikipedia: strike hardware": ("wikipedia", views("wiki_hardware")),
        "Wikipedia (Hebrew): Home Front Command": ("wikipedia", views("wiki_homefront")),
        "Wikipedia (Persian): Israel": ("wikipedia", views("wiki_fa_israel")),
        "Oil price, 5-day change": ("markets", change(c["brent"])),
        "Oil volatility (OVX)": ("markets", z(carry(c["ovx"]))),
        "Shekel, 5-day change": ("markets", change(c["usd_ils"])),
        "GPS jamming: Iran and the Gulf": ("gps", jamming("gps_iran")),
        "GPS jamming: Israel and neighbors": ("gps", jamming("gps_israel")),
        "Internet: Iranian networks lost": ("internet", z(
            {d: -v for d, v in c["iran_networks"].items()})),
    }


def in_week_before(day: date, start: datetime) -> bool:
    return published(day) < start <= published(day) + HORIZON


@dataclass(frozen=True)
class SourceMap:
    sources: list[SourceResult]
    families: list[tuple[int, int, int, int]]   # at least k, share of days %, episodes, wars
    loudest: list[tuple[date, date]]            # episodes with the most families
    lucky: float                                # sources expected to catch both wars by luck


def score_sources(history: Path, a_year: float = ALARMS_A_YEAR,
                  scores: dict[str, tuple[str, Series]] | None = None) -> SourceMap:
    """Score every source at one alarm budget. Pass `scores` to reuse the measures."""
    ledger = load_ledger(history / "events.csv")
    wars = campaigns(ledger)
    events = {e.id: e for e in ledger}
    openers = [events[i] for i in ROUND_OPENERS]
    reference = readings(load_series(history / "iran_daily.csv"), wars, SECOND)
    days = scored_days(reference, ledger, onsets(ledger))

    def rings(days_rung: frozenset[date], event: LedgerEvent) -> bool:
        return any(in_week_before(d, event.start) for d in days_rung)

    def no_war_after(group: Sequence[date]) -> bool:
        return not any(followed(reference[d], openers) for d in group)

    results = []
    for name, (family, x) in (scores or measures(history, wars)).items():
        scored = [d for d in days if d in x]
        past = [d for d in scored if published(d) < openers[0].start]
        level = math.inf
        for candidate in sorted({x[d] for d in past}, reverse=True):
            found = len(spans([d for d in past if x[d] >= candidate]))
            if found > a_year * len(past) / 365.25:
                break
            level = candidate
        rang = frozenset(d for d in x if x[d] >= level)
        episodes = spans([d for d in scored if d in rang])
        weeks = sorted(max(x[w] for i in range(7) if (w := d - timedelta(days=i)) in x)
                       for d in scored)

        def peak(e: LedgerEvent, x: Series = x, weeks: list[float] = weeks) -> int | None:
            week = [x[d] for d in x if in_week_before(d, e.start)]
            return round(100 * sum(w < max(week) for w in weeks) / len(weeks)) if week else None

        def during(e: LedgerEvent, x: Series = x,
                   rang: frozenset[date] = rang) -> bool | None:
            days_in = [d for k in range(1, 8) if (d := e.start.date() + timedelta(days=k)) in x]
            return True if rang.intersection(days_in) else None if len(days_in) < 5 else False
        results.append(SourceResult(
            name, family, scored[0], level, rang,
            before={i: rings(rang, events[i])
                    if any(in_week_before(d, events[i].start) for d in x) else None
                    for i in (*WARS, *CALLED_OFF)},
            after={e.id: during(e) for e in openers},
            peak={e.id: peak(e) for e in openers},
            false_alarms=sum(map(no_war_after, episodes)) / (len(scored) / 365.25),
            cover=sum(any(d - timedelta(days=i) in rang for i in range(7)) for d in scored)
            / len(scored)))

    recent = [d for d in days if d >= FAMILIES_FROM]
    grouped: dict[str, set[date]] = {}
    for r in results:
        grouped.setdefault(r.family, set()).update(r.rang)
    count = {d: sum(any(d - timedelta(days=i) in rung for i in range(7))
                    for rung in grouped.values()) for d in recent}
    families = []
    for k in range(1, len(grouped) + 1):
        hot = [d for d in recent if count[d] >= k]
        families.append((k, round(100 * len(hot) / len(recent)), len(spans(hot)),
                         sum(any(followed(reference[d], [e]) for d in hot) for e in openers)))
    top = max(count.values())
    loudest = [(g[0], g[-1]) for g in spans([d for d in recent if count[d] == top])]
    return SourceMap(results, families, loudest, sum(r.cover ** 2 for r in results))


LABELS: Sequence[tuple[str, str]] = (
    ("S07", "June\n2025"), ("S09", "Feb\n2026"), ("S39", "Jan\n2027*"),
    ("N01", "June\n2019"), ("N02", "Jan\n2020"), ("N06", "May\n2025"),
    ("N07", "Jan\n2026"), ("N08", "Apr\n2026"))


def make_source_chart(m: SourceMap, path: Path) -> None:
    """Every source against the week before each war, each crisis, and the war itself."""
    fig, ax = plt.subplots(figsize=(11.5, 6.6))
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    war, crisis = "#c0392b", "#2a78d6"
    columns: list[tuple[float, str, str, Callable[[SourceResult], bool | None]]] = []

    def was(event: str, side: str) -> Callable[[SourceResult], bool | None]:
        return lambda r: (r.before if side == "before" else r.after)[event]
    for x, (event, label) in zip((0.0, 1.0, 2.0, 6.0, 7.0, 8.0, 9.0, 10.0), LABELS):
        columns.append((x, label, war if event in WARS else crisis, was(event, "before")))
    for x, (event, label) in zip((3.5, 4.5), LABELS[:2]):
        columns.append((x, label, "#6b6a64", was(event, "after")))
    rows = len(m.sources)
    for y, r in enumerate(m.sources):
        ax.axhline(y, color=GRID, linewidth=0.8, zorder=0)
        for x, _, color, value in columns:
            hit = value(r)
            if hit is None:
                ax.text(x, y, "partial" if x in (3.5, 4.5) else "no data", ha="center",
                        va="center", fontsize=7.5, color=MUTED, backgroundcolor=SURFACE)
            else:
                ax.scatter([x], [y], s=190, color=color if hit else SURFACE,
                           edgecolor=color if hit else "#c9c8c1", linewidth=1.4, zorder=3)
        ax.text(11.6, y, f"{r.false_alarms:.1f}", ha="center", va="center", fontsize=10, color=INK)
    for x, label, _, _ in columns:
        ax.text(x, -0.75, label, ha="center", va="bottom", fontsize=9, color=INK)
    for x, title, color in ((1.0, "Week BEFORE\na war", war),
                            (4.0, "Once the war\nhad begun", "#6b6a64"),
                            (8.0, "Week before a crisis\nthat ended without a strike", crisis),
                            (11.6, "False alarms\na year", INK)):
        ax.text(x, -1.75, title, ha="center", va="bottom", fontsize=10, color=color,
                fontweight="bold")
    ax.set_yticks(range(rows), [r.name for r in m.sources], fontsize=10, color=INK)
    ax.set_ylim(rows - 0.4, -2.9)
    ax.set_xlim(-0.6, 12.2)
    ax.set_xticks([])
    ax.tick_params(length=0)
    ax.spines[:].set_visible(False)
    fig.text(0.012, 0.015,
             "Filled: the source rang. Same alarm budget for all, set on the years before June "
             "2025: at most two a year. Staff reports use a raw share; general news is clipped.\n"
             "* Opened after scoring ended: shown, not scored. \"Official staff leaving\" "
             "was designed knowing the first two wars. "
             "Data: GDELT, Wikimedia, FRED, Bank of Israel, GPSJAM, IODA.",
             fontsize=8.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.055, 1, 1))
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)


def level_table(history: Path, scores: dict[str, tuple[str, Series]]) -> list[str]:
    """What changes if sources are allowed to ring more often."""
    lines = ["| Alarms allowed a year | Rang before June 2025 | Rang before Feb 2026 | "
             "Sources expected to catch both by luck |", "|---|---|---|---|"]
    for a_year in (2, 4, 6):
        m = score_sources(history, a_year, scores)
        rang = [", ".join(r.name for r in m.sources if r.before[i]) or "none"
                for i in ROUND_OPENERS]
        lines.append(f"| {a_year} | {rang[0]} | {rang[1]} | {m.lucky:.2f} |")
    return lines


def source_tables(m: SourceMap) -> Mapping[str, list[str]]:
    """Markdown tables for docs/SOURCE_MAP.md."""
    def mark(value: bool | None) -> str:
        return "partial data" if value is None else "**rang**" if value else "silent"
    sources = ["| Source | Since | Before June 2025 | Before Feb 2026 | "
               "Before Jan 2027, not scored | After June 2025, Feb 2026 began | "
               "Crises without a strike | False alarms a year | "
               "Week before, percentile (2025, 2026) |", "|---|---|---|---|---|---|---|---|---|"]
    for r in m.sources:
        seen = [r.before[i] for i in CALLED_OFF if r.before[i] is not None]
        sources.append(
            f"| {r.name} | {r.since:%Y-%m} | {mark(r.before['S07'])} | {mark(r.before['S09'])} | "
            f"{mark(r.before['S39'])} | "
            f"{mark(r.after['S07'])}, {mark(r.after['S09'])} | {sum(map(bool, seen))} of "
            f"{len(seen)} | {r.false_alarms:.1f} | {r.peak['S07']}, {r.peak['S09']} |")
    families = ["| Kinds of source ringing in the same week | Share of days | Episodes | "
                "Wars that followed within a week |", "|---|---|---|---|"]
    families += [f"| at least {k} | {share}% | {n} | {wars} of 2 |"
                 for k, share, n, wars in m.families]
    return {"sources": sources, "families": families}
