"""Charts for the strike watch: the run-up to each war against today, and the record."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

from .gdelt_events import DayCounts
from .report import GRID, INK, MUTED, SURFACE, style
from .strike_watch import Watch, run_up
from .warning import LedgerEvent

EPOCH = date(1970, 1, 1)
WAR, CALLED_OFF, OTHER, NOW = "#c0392b", "#2a78d6", "#8a8980", "#1f1f1e"
RUN_UPS = ("#e59a8f", WAR, "#6a3d9a")


def x(day: date) -> int:
    """A date as matplotlib counts it: days since 1970."""
    return (day - EPOCH).days


def draw_run_up(ax: Any, w: Watch, series: Mapping[str, DayCounts],
                openers: Sequence[LedgerEvent]) -> None:
    """Preparation reports in the 30 days before each war, and in the last 30."""
    for event, color in zip(openers, RUN_UPS):
        points = run_up(series, event.start)
        ax.plot([p[0] for p in points], [p[1] for p in points], color=color, linewidth=2.4)
        ax.annotate(event.label, points[-1], xytext=(6, 0), textcoords="offset points",
                     va="center", fontsize=9.5, color=color, fontweight="bold")
    if not w.war:         # during a war there is no run-up to compare
        points = run_up(series, w.preparation.stamp)
        ax.plot([p[0] for p in points], [p[1] for p in points], color=NOW, linewidth=2.4)
        ax.annotate("Now", points[-1], xytext=(6, 0), textcoords="offset points", va="center",
                     fontsize=9.5, color=NOW, fontweight="bold")
    ax.set_xlim(-30, 9)
    ax.set_ylim(bottom=0)
    ax.set_xticks([-30, -20, -10, 0], ["30 days\nbefore", "20", "10", "day it\nbegan"] if w.war else
                  ["30 days\nbefore", "20", "10", "day it\nbegan / today"])
    ax.yaxis.set_major_locator(MultipleLocator(5))
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.grid(axis="y", color=GRID, linewidth=1)
    ax.set_title("Reports of evacuations and force movements\n(% of articles on Iran)",
                  loc="left", fontsize=11, color=INK)
    style(ax)


def make_run_up_chart(w: Watch, series: Mapping[str, DayCounts],
                      openers: Sequence[LedgerEvent], path: Path) -> None:
    """The run-up panel alone: the one chart a newcomer can read."""
    fig, ax = plt.subplots(figsize=(10, 4.8))
    fig.patch.set_facecolor(SURFACE)
    draw_run_up(ax, w, series, openers)
    t = w.track
    fig.text(0.012, 0.012, f"The same alarm also rang in {t.episodes - t.before_war} episodes "
             "since 2018 that led to no war. Data: GDELT.", fontsize=9, color=MUTED)
    fig.tight_layout(rect=(0, 0.045, 1, 1))
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)


def make_watch_chart(w: Watch, series: Mapping[str, DayCounts], openers: Sequence[LedgerEvent],
                     path: Path) -> None:
    """Left: preparation reports in the 30 days before each war, and in the last 30.
    Right: every past case and today by preparation and general coverage."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5.6), gridspec_kw={"width_ratios": [1, 1.1]})
    fig.patch.set_facecolor(SURFACE)

    draw_run_up(ax1, w, series, openers)

    ax2.scatter([g for g, _ in w.history.values()], [p for _, p in w.history.values()],
                s=7, color="#dddcd6", linewidths=0, label="Every day since 2018")
    ax2.axhline(w.preparation_bar, color=MUTED, linewidth=1, linestyle=(0, (4, 3)))
    ax2.axvline(w.general_bar, color=MUTED, linewidth=1, linestyle=(0, (4, 3)))
    for kind, color, name in (("limited", OTHER, "Strike, no war"),
                              ("called_off", CALLED_OFF, "Crisis, no strike"),
                              ("war", WAR, "Day before a war")):
        group = [(c.general.index, c.preparation.index) for c in w.cases if c.kind == kind]
        if group:
            ax2.scatter([g for g, _ in group], [p for _, p in group], s=70, color=color,
                        edgecolor=SURFACE, linewidth=1.2, label=name, zorder=3)
    ax2.scatter([w.general.index], [w.preparation.index], marker="*", s=260, color=NOW,
                edgecolor=SURFACE, linewidth=1.2, zorder=4,
                label=f"{'During the war' if w.war else 'Now'} ({w.preparation.day})")
    for case in w.cases:
        if case.kind == "war":
            ax2.annotate(case.label, (case.general.index, case.preparation.index),
                         xytext=(-8, 0), textcoords="offset points", ha="right", va="center",
                         fontsize=9, color=WAR, fontweight="bold")
    ax2.set_xlabel("General coverage score: volume, tone, talks  (higher = more alarmed)",
                   fontsize=9, color=MUTED)
    ax2.set_ylabel("Preparation reports  (higher = more)", fontsize=9, color=MUTED)
    ax2.set_title("Preparation reports were up before the first two wars, not before the third\n"
                  "Dashed lines: alarm level, the top 10% of days", loc="left", fontsize=11,
                  color=INK)
    ax2.legend(loc="lower right", fontsize=8.5, frameon=True, facecolor=SURFACE, edgecolor=GRID)
    style(ax2)

    t = w.track
    fig.text(0.012, 0.012, f"Dots show the last reading; before the 2026 war the "
             f"alarm rang earlier that week. It also rang in {t.episodes - t.before_war} "
             f"episodes since 2018 that led to no war. "
             f"Data: GDELT, through {w.preparation.day}.", fontsize=9, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)


def make_record_chart(w: Watch, openers: Sequence[LedgerEvent], path: Path) -> None:
    """The preparation measure since 2018, with every alarm episode and the wars."""
    fig, ax = plt.subplots(figsize=(12, 3.9))
    fig.patch.set_facecolor(SURFACE)
    days = sorted(w.history)
    values: list[float] = []
    line: list[date] = []
    for d in days:
        if line and d - line[-1] > timedelta(days=5):
            line.append(d - timedelta(days=1))
            values.append(float("nan"))       # a gap in the data is a gap in the line
        line.append(d)
        values.append(w.history[d][1])
    ax.plot([x(d) for d in line], values, color="#b9b8b0", linewidth=0.8)
    ax.axhline(w.preparation_bar, color=MUTED, linewidth=1, linestyle=(0, (4, 3)))
    wars = [e.start.date() for e in openers]
    for first, last in w.episodes:
        hit = any(timedelta(0) < s - last <= timedelta(days=9) or first <= s <= last for s in wars)
        ax.axvspan(x(first) - 3, x(last) + 3, ymin=0.9, ymax=1,
                   color=WAR if hit else CALLED_OFF, linewidth=0)
    for e in openers:
        ax.axvline(x(e.start.date()), color=WAR, linewidth=1.6)
        height = -2.9 if e.start.date() <= w.track.last else -2.2     # labels must not meet
        ax.annotate(e.label, (x(e.start.date()), height), xytext=(-5, 0),
                    textcoords="offset points", ha="right", fontsize=9.5, color=WAR,
                    fontweight="bold")
    ax.axvspan(x(w.track.last), x(days[-1]) + 20, color="#efeee9", linewidth=0, zorder=0)
    ax.annotate("not scored", (x(w.track.last) + 6, 5.5), fontsize=8.5, color=MUTED)
    ax.set_ylim(-3.4, 6.2)
    ax.set_xlim(x(days[0]), x(days[-1]) + 20)
    ax.xaxis_date()
    ax.grid(axis="y", color=GRID, linewidth=1)
    t = w.track
    ax.set_title(f"{t.episodes} alarms (marks on top), {t.before_war} before a war (red). "
                 f"Preparation reports against baseline, scored {t.first:%B %Y} to {t.last:%B %Y}",
                 loc="left", fontsize=11,
                 color=INK)
    style(ax)
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)
