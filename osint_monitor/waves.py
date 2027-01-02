"""What followed each wave of preparation reports (docs/THIRD_WAR.md).

Exploratory. Written after the war of January 2027 and after the results were known: the
30-day window and the grouping were not fixed in advance. It counts what happened around
every alarm, so that a reader can see how often the same signal led to nothing.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping, Sequence
from datetime import date, timedelta

from .backtest import WARS
from .gdelt_events import DayCounts
from .strike_watch import Watch, spans
from .warning import COMPONENTS, COOLDOWN, SECOND, LedgerEvent, campaigns, published, readings

MONTH, WEEK = timedelta(days=30), timedelta(days=7)
KINDS = {
    "war": "A war opened within 30 days",
    "strike": "A limited strike",
    "near_miss": "A strike that was called off or put off",
    "related": "A related event: sabotage, killing, attack elsewhere",
    "none": "No event in the ledger",
}


def alarm_waves(index: Mapping[date, float], level: float,
                wars: Sequence[LedgerEvent]) -> list[list[date]]:
    """Alarm days outside the wars and the two weeks after them, grouped into waves."""
    def at_war(d: date) -> bool:
        return any(w.start.date() <= d <= w.end.date() + COOLDOWN for w in wars)
    return spans([d for d in sorted(index) if index[d] >= level and not at_war(d)])


def before_war(d: date, war: LedgerEvent) -> bool:
    return published(d) < war.start <= published(d) + MONTH


def kind_of(wave: Sequence[date], ledger: Sequence[LedgerEvent]) -> str:
    """The most serious event from a week before the wave to 30 days after it."""
    if any(before_war(d, e) for d in wave for e in ledger if e.id in WARS):
        return "war"
    near = {e.type for e in ledger if e.id not in WARS
            and wave[0] - WEEK <= e.start.date() <= wave[-1] + MONTH}
    return next((k for k in ("strike", "near_miss", "related") if k in near), "none")


def wave_tables(series: Mapping[str, DayCounts], ledger: Sequence[LedgerEvent],
                watch: Watch) -> dict[str, list[str]]:
    """Markdown blocks: the 30-day test, and what each wave was followed by."""
    wars = [e for e in ledger if e.id in WARS]
    newest = max(w.start.date() for w in wars)
    test = ["| Measure | Waves | Followed by a war within 30 days | Wars with an alarm in the "
            "30 days before | Any day with an alarm in the last 30 |", "|---|---|---|---|---|"]
    kinds: list[str] = []
    for name, parts, level in (("Reports of preparation", SECOND, watch.preparation_bar),
                               ("General coverage", COMPONENTS, watch.general_bar)):
        index = {d: r.index for d, r in readings(series, campaigns(ledger), parts).items()
                 if d < newest}
        waves = alarm_waves(index, level, wars)
        days = [d for wave in waves for d in wave]
        hits = sum(any(before_war(d, w) for d in wave for w in wars) for wave in waves)
        seen = [f"{w.start:%B %Y}" for w in wars if any(before_war(d, w) for d in days)]
        cover = sum(any(0 <= (d - a).days < 30 for a in days) for d in index) / len(index)
        test.append(f"| {name} | {len(waves)} | {hits} | {len(seen)} of {len(wars)}"
                    f"{': ' if seen else ''}{', '.join(seen)} | {100 * cover:.0f}% |")
        if parts == SECOND:
            count = Counter(kind_of(wave, ledger) for wave in waves)
            kinds = ["| Around the wave | Waves |", "|---|---|",
                     *(f"| {text} | {count[k]} |" for k, text in KINDS.items()),
                     f"| **All** | **{len(waves)}** |"]
    return {"waves": test, "kinds": kinds}
