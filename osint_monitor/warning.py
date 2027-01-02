"""The strike-warning reading: where Iran coverage stands against its own past.

The method is fixed in docs/PROTOCOL.md. In short: three daily measures from
the GDELT event files, each compared with its last 90 peacetime days, averaged
with equal weights. Nothing is fitted to past strikes, because there are too
few of them to fit anything to.

The reading describes coverage. It is not a probability of a strike.
"""

from __future__ import annotations

import csv
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from statistics import mean, median

from .gdelt_events import DayCounts

# "coercion" was meant to be a fourth. Only 14 of 100 checked articles were
# about pressure on Iran, so the protocol dropped it before anything was scored.
COMPONENTS = ("attention", "talks", "tone")
SECOND = ("preparation",)            # tested after the index failed: exploratory

SMOOTH_DAYS, SMOOTH_MIN = 3, 2       # a reading is a 3-day mean of at least 2 valid days
BASELINE_DAYS, BASELINE_MIN = 90, 60
BASELINE_LAG = 7                     # the baseline ends a week before the reading
COOLDOWN = timedelta(days=14)        # after a campaign, coverage is still about the war
CLIP = 5.0
MIN_FILE_SHARE = 0.35                # a file this small next to its neighbors is broken
PUBLISHED_HOUR = 7                   # the file for day D is out by D+1, 07:00 UTC


# --- the event ledger ----------------------------------------------------------

@dataclass(frozen=True)
class LedgerEvent:
    id: str
    type: str               # strike, near_miss or related
    label: str
    start: datetime
    end: datetime
    onset: bool
    scored: str = "no"      # yes, sensitivity or no: the frozen role in the backtest
    scale: str = ""
    context: str = ""
    sources: tuple[str, ...] = field(default=())


def parse_time(text: str) -> datetime:
    """An ISO date or timestamp as an aware UTC datetime."""
    moment = datetime.fromisoformat(text.strip().replace("Z", "+00:00"))
    return moment if moment.tzinfo else moment.replace(tzinfo=timezone.utc)


ONGOING = datetime(2100, 1, 1, tzinfo=timezone.utc)     # "ongoing" in the ledger: no end yet


def parse_end(row: Mapping[str, str]) -> datetime:
    """When an event ended. An open war has no end, so none of its days enter a baseline."""
    end = row["end_utc"].strip()
    return ONGOING if end == "ongoing" else parse_time(end or row["start_utc"])


def load_ledger(path: str | Path) -> list[LedgerEvent]:
    with Path(path).open(encoding="utf-8", newline="") as f:
        return [LedgerEvent(
            id=r["id"], type=r["type"], label=r["label"], start=parse_time(r["start_utc"]),
            end=parse_end(r), onset=r["is_onset"] == "yes",
            scored=r["scored"], scale=r["scale"], context=r["warning_context"],
            sources=tuple(r[k] for k in ("source1_url", "source2_url") if r[k]),
        ) for r in csv.DictReader(f)]


def onsets(ledger: Sequence[LedgerEvent]) -> list[LedgerEvent]:
    return sorted((e for e in ledger if e.type == "strike" and e.onset), key=lambda e: e.start)


def campaigns(ledger: Sequence[LedgerEvent],
              gap: timedelta = COOLDOWN) -> list[tuple[date, date]]:
    """Strike periods, merged when less than `gap` of quiet lies between them."""
    spans: list[tuple[date, date]] = []
    for e in sorted((e for e in ledger if e.type == "strike"), key=lambda e: e.start):
        start, end = e.start.date(), e.end.date()
        if spans and start - spans[-1][1] < gap:
            spans[-1] = (spans[-1][0], max(spans[-1][1], end))
        else:
            spans.append((start, end))
    return spans


def published(day: date) -> datetime:
    """When the event file for a day is out: the next morning."""
    return datetime(day.year, day.month, day.day, PUBLISHED_HOUR,
                    tzinfo=timezone.utc) + timedelta(days=1)


# --- the reading ------------------------------------------------------------------

@dataclass(frozen=True)
class Reading:
    day: date                       # last day of coverage included
    index: float
    parts: dict[str, float]         # z-score of each component
    raw: dict[str, float]           # the 3-day means behind them
    baseline: tuple[date, date]     # first and last day it was compared with

    @property
    def stamp(self) -> datetime:
        """The moment this reading could first have been known."""
        return published(self.day)


def valid_days(series: Mapping[str, DayCounts]) -> dict[date, DayCounts]:
    """The series without broken files: a truncated file is not a quiet day."""
    days = {date.fromisoformat(d): row for d, row in series.items()}
    out = {}
    for day, row in days.items():
        near = [days[d].events_all for i in range(-14, 15)
                if i and (d := day + timedelta(days=i)) in days]
        if row.iran and (not near or row.events_all >= MIN_FILE_SHARE * median(near)):
            out[day] = row
    return out


def measures(row: DayCounts) -> dict[str, float]:
    """The four components for one day, each signed so that higher is more tense."""
    return {
        "attention": 100 * row.iran_events / row.events_all,
        "talks": -100 * row.talks / row.iran,
        "tone": -row.tone,
        "preparation": 100 * row.preparation / row.iran,
    }


def robust_z(value: float, baseline: Sequence[float]) -> float:
    """Distance from the baseline median in robust standard deviations, clipped."""
    center = median(baseline)
    spread = 1.4826 * median(abs(b - center) for b in baseline)
    if spread == 0:
        return 0.0
    return max(-CLIP, min(CLIP, (value - center) / spread))


def readings(series: Mapping[str, DayCounts], wars: Sequence[tuple[date, date]],
             components: Sequence[str] = COMPONENTS) -> dict[date, Reading]:
    """A reading for every day with enough data behind it.

    Each reading uses only days up to its own, so past readings are what the
    tool would have shown at the time.
    """
    valid = valid_days(series)
    smooth: dict[date, dict[str, float]] = {}
    for day in valid:
        window = [measures(valid[d]) for i in range(SMOOTH_DAYS)
                  if (d := day - timedelta(days=i)) in valid]
        if len(window) >= SMOOTH_MIN:
            smooth[day] = {k: mean(m[k] for m in window) for k in window[0]}

    def peacetime(day: date, seen_from: date) -> bool:
        # A campaign counts only once it has begun, seen from the reading's day.
        return not any(start <= day <= end + COOLDOWN for start, end in wars
                       if start <= seen_from)

    out = {}
    order = sorted(smooth)
    for i, day in enumerate(order):
        base: list[date] = []
        for past in reversed(order[:i]):
            if day - past > timedelta(days=BASELINE_LAG) and peacetime(past, day):
                base.append(past)
                if len(base) == BASELINE_DAYS:
                    break
        if len(base) < BASELINE_MIN:
            continue
        parts = {k: robust_z(smooth[day][k], [smooth[b][k] for b in base])
                 for k in components}
        out[day] = Reading(day, mean(parts.values()), parts, smooth[day],
                           (base[-1], base[0]))
    return out


def percentile(value: float, past: Sequence[float]) -> int:
    """Share of past values below this one, in percent."""
    return round(100 * sum(p < value for p in past) / len(past)) if past else 0
