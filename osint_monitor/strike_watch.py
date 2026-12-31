"""The strike watch: what the coverage looked like before two wars, and today.

Combines the reading (warning.py), its track record (backtest.py) and the
frozen ledger into one state that the report, the brief and the forward log
all use. The wording rules are fixed in docs/PROTOCOL.md: no probability, no
"predicts", and every statement of a pattern comes with how often the same
pattern led to nothing.
"""

from __future__ import annotations

import csv
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np

from .backtest import (
    ALARM_BUDGET,
    EPISODE_GAP,
    ROUND_OPENERS,
    followed,
    last_known,
    scored_days,
)
from .gdelt_events import DayCounts, headline
from .report import md_cell, md_link
from .warning import (
    SECOND,
    LedgerEvent,
    Reading,
    campaigns,
    onsets,
    percentile,
    published,
    readings,
)

CALLED_OFF = ("N01", "N02", "N06", "N07", "N08")
SIGNS = {
    "drawdown": "Embassy drawdown or departure order",
    "airspace": "Airspace closed or flights suspended",
    "forces": "Announced force movement",
    "deadline": "Explicit threat or deadline",
    "trigger": "Trigger attack in the last 14 days",
    "talks": "Talks scheduled or under way",
    "iaea": "IAEA or UN step",
}
LOG_FIELDS = ("published_utc", "logged_utc", "coverage_through", "preparation",
              "preparation_percentile", "preparation_high", "general", "general_percentile",
              "general_high", "version")


@dataclass(frozen=True)
class Track:
    """How often the preparation alarm rang on the scored days, and what followed."""

    first: date
    last: date
    episodes: int
    before_war: int
    quiet_episodes: int      # alarms while general coverage was not at alarm level
    loud_episodes: int
    loud_before_war: int


@dataclass(frozen=True)
class Case:
    id: str
    label: str
    kind: str                # war, called_off or limited
    preparation: Reading
    general: Reading


@dataclass(frozen=True)
class Watch:
    preparation: Reading
    general: Reading
    preparation_pct: int
    general_pct: int
    preparation_bar: float   # alarm level: the top 10% of scored days
    general_bar: float
    track: Track
    cases: list[Case]
    history: dict[date, tuple[float, float]] = field(repr=False)   # general, preparation
    episodes: list[tuple[date, date]] = field(repr=False, default_factory=list)
    articles: list[str] = field(default_factory=list)

    @property
    def preparation_high(self) -> bool:
        return self.preparation.index >= self.preparation_bar

    @property
    def general_high(self) -> bool:
        return self.general.index >= self.general_bar


def spans(days: Sequence[date]) -> list[list[date]]:
    """Alarm days grouped into episodes."""
    out: list[list[date]] = []
    for d in days:
        if out and d - out[-1][-1] <= EPISODE_GAP:
            out[-1].append(d)
        else:
            out.append([d])
    return out


def build_watch(series: Mapping[str, DayCounts], ledger: Sequence[LedgerEvent],
                articles: Sequence[str] = ()) -> Watch:
    """The newest reading, its track record, and every past case on the same scale."""
    wars = campaigns(ledger)
    general, preparation = readings(series, wars), readings(series, wars, SECOND)
    strikes = onsets(ledger)
    openers = [e for e in strikes if e.id in ROUND_OPENERS]
    days = [d for d in scored_days(preparation, ledger, strikes) if d in general]
    bar_p = float(np.quantile([preparation[d].index for d in days], 1 - ALARM_BUDGET))
    bar_g = float(np.quantile([general[d].index for d in days], 1 - ALARM_BUDGET))

    def hits(groups: Sequence[Sequence[date]]) -> int:
        return sum(any(followed(preparation[d], openers) for d in g) for g in groups)
    high = [d for d in days if preparation[d].index >= bar_p]
    every = spans(high)
    quiet = spans([d for d in high if general[d].index < bar_g])
    loud = spans([d for d in high if general[d].index >= bar_g])

    cases = []
    for e in ledger:
        if e not in strikes and e.id not in CALLED_OFF:
            continue
        p, g = last_known(preparation, e), last_known(general, e)
        if p and g:
            kind = ("war" if e in openers else "limited" if e in strikes else "called_off")
            cases.append(Case(e.id, e.label, kind, p, g))
    cases.sort(key=lambda c: c.preparation.day)

    now = max(preparation.keys() & general.keys())
    past = [d for d in preparation if d in general and d < now]
    return Watch(
        preparation=preparation[now], general=general[now],
        preparation_pct=percentile(preparation[now].index, [preparation[d].index for d in past]),
        general_pct=percentile(general[now].index, [general[d].index for d in past]),
        preparation_bar=bar_p, general_bar=bar_g,
        track=Track(days[0], days[-1], len(every), hits(every), len(quiet), len(loud), hits(loud)),
        cases=cases,
        history={d: (general[d].index, preparation[d].index) for d in [*past, now]},
        episodes=[(g[0], g[-1]) for g in every], articles=list(articles))


# --- wording ------------------------------------------------------------------------

def bottom_line(w: Watch) -> str:
    """The one sentence a reader takes away."""
    t = w.track
    if not w.preparation_high:
        level = ("above its alarm level" if w.general_high else
                 "just under its alarm level" if w.general_pct >= 85 else "not alarmed")
        return ("The surge in reports of evacuations and force movements that came before both "
                "wars with Iran is not in the coverage now. General coverage is "
                f"{level} (percentile {w.general_pct}). Neither measure has separated wars from "
                "false alarms, so this is not reassurance.")
    if w.general_high:
        return ("Reports of evacuations and force movements are surging, and so is the general "
                f"alarm. In {t.loud_episodes} past episodes that looked like this, "
                f"{t.loud_before_war} were followed by war within a week.")
    return ("Reports of evacuations and force movements are surging while general coverage is "
            "below its alarm level. This is how coverage looked before both wars. It also looked "
            f"like this in {t.quiet_episodes - t.before_war} episodes that led to no war.")


def record(w: Watch) -> str:
    t = w.track
    return (f"Track record, {t.first:%B %Y} to {t.last:%B %Y}: the preparation measure rang in "
            f"{t.episodes} separate episodes. {t.before_war} were followed within a week by a war "
            f"with Iran, {t.episodes - t.before_war} were not. There were two wars, and it rang "
            "before both.")


LIMITS = [
    "Two wars are two cases. This is a documented comparison, not a statistical forecast, and "
    "it gives no date and no percentage for a third.",
    "The preparation measure was defined after the first index had failed, on the same events. "
    "It is a hypothesis under test in the forward log.",
    "It was a coin flip in the backtest (AUC 0.52), and it rings about seven times a year.",
    "US carriers, tankers and fighters are already in the region. A third round could open "
    "without a new wave of deployments for the media to report.",
    "Undisclosed low-level strikes were reported from September 2026 on. They are treated as "
    "background, and they mean that recent months are not a clean baseline.",
    "The measure reads English words in article addresses. On ordinary days most matches have "
    "nothing to do with a strike on Iran.",
]


def past_and_present(w: Watch) -> list[tuple[str, str, date, float, float, float]]:
    """Table rows: label, outcome, coverage through, preparation share, both z-scores."""
    outcome = {"war": "war", "called_off": "no strike", "limited": "strike, no war"}
    rows = [(c.label, outcome[c.kind], c.preparation.day, c.preparation.raw["preparation"],
             c.preparation.index, c.general.index)
            for kind in ("war", "called_off", "limited") for c in w.cases if c.kind == kind]
    p = w.preparation
    return [*rows, ("Now", "open", p.day, p.raw["preparation"], p.index, w.general.index)]


def load_signs(path: str | Path) -> dict[tuple[str, str], dict[str, str]]:
    """The indications matrix, keyed by case and sign."""
    with Path(path).open(encoding="utf-8", newline="") as f:
        return {(r["case_id"], r["indicator"]): r for r in csv.DictReader(f)}


def watch_lines(w: Watch) -> list[str]:
    """Markdown section for the report."""
    p, g = w.preparation, w.general
    lines = [
        "## Strike watch", "",
        f"**{bottom_line(w)}**", "",
        f"- Preparation reports: {p.raw['preparation']:.1f}% of articles on Iran, "
        f"{p.index:+.1f} against its baseline, percentile {w.preparation_pct} since 2018 "
        f"(alarm level {w.preparation_bar:+.1f}).",
        f"- General coverage (volume, tone, talks): {g.index:+.1f}, percentile {w.general_pct} "
        f"(alarm level {w.general_bar:+.1f}).",
        f"- {record(w)}",
        f"- Coverage through {p.day}, compared with {p.baseline[0]} to {p.baseline[1]}, "
        "without war periods.", "",
        "![Before two wars and now](strike_watch.png)", "",
        "| Case | What followed | Coverage through | Preparation share | Preparation | General |",
        "|---|---|---|---|---|---|",
    ]
    lines += [f"| {md_cell(label)} | {what} | {day} | {share:.1f}% | {prep:+.1f} | {gen:+.1f} |"
              for label, what, day, share, prep, gen in past_and_present(w)]
    if w.articles:
        lines += ["", f"Preparation reports in the newest file ({p.day}):", ""]
        lines += [f"- {md_link(headline(u), u)}" for u in w.articles]
    lines += ["", "What this cannot tell you:", ""] + [f"- {x}" for x in LIMITS] + [""]
    return lines


# --- the forward log -------------------------------------------------------------------

def append_log(path: str | Path, w: Watch, now: datetime, version: str) -> bool:
    """Add the reading to the log unless that day is already there. Never edits a row."""
    path = Path(path)
    rows = []
    if path.exists():
        with path.open(encoding="utf-8", newline="") as f:
            rows = [r["coverage_through"] for r in csv.DictReader(f)]
    day = w.preparation.day.isoformat()
    if day in rows:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        if not rows:
            writer.writerow(LOG_FIELDS)
        writer.writerow([
            w.preparation.stamp.strftime("%Y-%m-%dT%H:%MZ"), now.strftime("%Y-%m-%dT%H:%MZ"), day,
            round(w.preparation.index, 2), w.preparation_pct, w.preparation_high,
            round(w.general.index, 2), w.general_pct, w.general_high, version])
    return True


def run_up(series: Mapping[str, DayCounts], start: datetime,
           days: int = 30) -> list[tuple[int, float]]:
    """Preparation share on the days before a moment: (days before, percent).

    A day whose file was not out yet at that moment is left off.
    """
    out = []
    for back in range(days, 0, -1):
        day = start.date() - timedelta(days=back)
        row = series.get(day.isoformat())
        if row and row.iran and published(day) <= start:
            out.append((-back, 100 * row.preparation / row.iran))
    return out
