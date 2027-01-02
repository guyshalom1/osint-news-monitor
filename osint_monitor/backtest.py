"""Score the reading against past strikes and near misses (docs/PROTOCOL.md)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from math import comb
from typing import Any

import numpy as np
import numpy.typing as npt

from .warning import LedgerEvent, Reading, campaigns

Array = npt.NDArray[Any]
HORIZON = timedelta(days=7)
ALARM_BUDGET = 0.10
EPISODE_GAP = timedelta(days=7)     # alarm days this close belong to one episode


def at_risk(readings: Mapping[date, Reading], ledger: Sequence[LedgerEvent]) -> list[date]:
    """Days on which an onset could follow: outside campaigns and the week after one.

    A reading published on the morning of an onset is kept when the strike came
    later that day: it was already known.
    """
    starts = {span: min(e.start for e in ledger
                        if e.type == "strike" and e.start.date() == span[0])
              for span in campaigns(ledger)}
    return [d for d in sorted(readings)
            if not any(starts[span] <= readings[d].stamp
                       and readings[d].stamp.date() <= span[1] + HORIZON for span in starts)]


def followed(reading: Reading, events: Sequence[LedgerEvent]) -> bool:
    """True if one of the events began within the horizon after the reading was known."""
    return any(reading.stamp < e.start <= reading.stamp + HORIZON for e in events)


def auc(scores: Array, labels: Array) -> float:
    """Chance that a random pre-strike day scores above a random other day."""
    order = np.argsort(scores, kind="stable")
    ranks = np.empty(len(scores))
    ranks[order] = np.arange(1, len(scores) + 1)
    for value in np.unique(scores[labels]):      # average the ranks of ties
        tied = scores == value
        ranks[tied] = ranks[tied].mean()
    n = int(labels.sum())
    return float((ranks[labels].sum() - n * (n + 1) / 2) / (n * (len(scores) - n)))


@dataclass(frozen=True)
class ShiftTest:
    auc: float
    p: float
    needed: float     # the AUC that 95% of random placements stay under


def shift_test(scores: Array, labels: Array) -> ShiftTest:
    """AUC with a p-value from every circular shift of the onset labels.

    Coverage is autocorrelated, so neighboring days are not independent
    evidence. Shifting the labels as a block keeps that structure.
    """
    n = int(labels.sum())
    order = np.argsort(np.argsort(scores, kind="stable"), kind="stable") + 1.0
    observed = auc(scores, labels)
    null = np.array([(order[np.roll(labels, k)].sum() - n * (n + 1) / 2)
                     / (n * (len(scores) - n)) for k in range(1, len(scores))])
    p = (1 + int((null >= observed - 1e-12).sum())) / (1 + len(null))
    return ShiftTest(observed, p, float(np.quantile(null, 0.95)))


def exact_interval(k: int, n: int, level: float = 0.95) -> tuple[float, float]:
    """Clopper-Pearson interval for k of n."""
    if n == 0:
        return 0.0, 1.0

    def tail(p: float, ks: range) -> float:
        return sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in ks)

    def solve(ks: range, rising: bool) -> float:
        lo, hi = 0.0, 1.0
        for _ in range(50):
            mid = (lo + hi) / 2
            if (tail(mid, ks) < (1 - level) / 2) == rising:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2
    low = 0.0 if k == 0 else solve(range(k, n + 1), True)
    high = 1.0 if k == n else solve(range(k + 1), False)
    return low, high


@dataclass(frozen=True)
class Alarms:
    threshold: float
    caught: list[str]
    missed: list[str]
    episodes: list[tuple[date, date, bool]]   # first day, last day, followed by an onset

    @property
    def hits(self) -> int:
        return sum(hit for _, _, hit in self.episodes)


def alarms(readings: Mapping[date, Reading], days: Sequence[date],
           strikes: Sequence[LedgerEvent], budget: float = ALARM_BUDGET) -> Alarms:
    """What an analyst would have lived through with an alarm on the top `budget` of days."""
    threshold = float(np.quantile([readings[d].index for d in days], 1 - budget))
    hot = [d for d in days if readings[d].index >= threshold]
    spans: list[list[date]] = []
    for d in hot:
        if spans and d - spans[-1][-1] <= EPISODE_GAP:
            spans[-1].append(d)
        else:
            spans.append([d])
    episodes = [(s[0], s[-1], any(followed(readings[d], strikes) for d in s)) for s in spans]
    caught = [e.id for e in strikes if any(followed(readings[d], [e]) for d in hot)]
    return Alarms(threshold, caught, [e.id for e in strikes if e.id not in caught], episodes)


def peak_before(readings: Mapping[date, Reading], event: LedgerEvent) -> Reading | None:
    """The highest reading known in the week before an event began."""
    known = [r for r in readings.values() if r.stamp < event.start <= r.stamp + HORIZON]
    return max(known, key=lambda r: r.index, default=None)


# --- the frozen run ------------------------------------------------------------------

LAST_SCORED = date(2026, 8, 29)     # later days cannot be labeled quiet: see the protocol
DISPUTED = (date(2022, 2, 1), date(2022, 2, 14))     # S02, known only from later reports
ROUND_OPENERS = ("S07", "S09")      # the two wars the frozen backtest is scored on
LATER_WARS = ("S39",)               # opened after scoring ended: shown, never scored
WARS = (*ROUND_OPENERS, *LATER_WARS)


def scored_days(readings: Mapping[date, Reading], ledger: Sequence[LedgerEvent],
                strikes: Sequence[LedgerEvent]) -> list[date]:
    """The days of the main run: an onset was possible and the outcome is known."""
    unclear = [e for e in ledger if e.scored == "sensitivity" and e not in strikes]

    def clean(day: date) -> bool:
        first, last = day + timedelta(days=1), day + timedelta(days=1) + HORIZON
        return not (first <= DISPUTED[1] and last >= DISPUTED[0]
                    or followed(readings[day], unclear))
    return [d for d in at_risk(readings, ledger) if d <= LAST_SCORED and clean(d)]


def arrays(readings: Mapping[date, Reading], days: Sequence[date],
           strikes: Sequence[LedgerEvent],
           part: str | None = None) -> tuple[Array, Array]:
    scores = [readings[d].parts[part] if part else readings[d].index for d in days]
    return np.array(scores), np.array([followed(readings[d], strikes) for d in days])


def last_known(readings: Mapping[date, Reading], event: LedgerEvent) -> Reading | None:
    """The newest reading that existed when the event began."""
    known = [r for r in readings.values() if r.stamp < event.start]
    newest = max(known, key=lambda r: r.day, default=None)
    return newest if newest and event.start - newest.stamp <= HORIZON else None
