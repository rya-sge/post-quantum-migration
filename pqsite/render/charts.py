"""Graphs made by the build: the one entry every page uses for a chart (pq-readability-nav#D9, #D22).

A page passes rows and words, never SVG. Each chart is a `<figure>` whose text carries every number; the inline SVG
bars beside that text are aria-hidden pictures of the same numbers. Fills come from CSS classes (no `style`
attribute, log D151), with a pattern per level so that colour is never the only cue (log D92). The Algorithms size
chart (`algorithms.py`) keeps its own markup.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Callable

from .base import esc

# Every level a segment may take, in drawing order: the LEGEND levels in LEGEND order (`sitedata.LEGEND`; this module
# imports no page data, so the list is repeated here and a new level must be added in both), then "not-recorded" and
# "count", the single-colour bar. Each maps to the marks drawn over its colour in an 8 by 8 tile and the tile's
# rotation: "" is a plain fill.
_TILE = 8
_DOTS = '<rect x="3" y="3" width="2" height="2"/>'
_STRIPE_ACROSS = '<rect y="3" width="8" height="2"/>'
_STRIPE_UP = '<rect x="3" width="2" height="8"/>'
_GRID = _STRIPE_ACROSS + _STRIPE_UP
_CHECKER = '<rect width="4" height="4"/><rect x="4" y="4" width="4" height="4"/>'
_DASHES = '<rect y="3" width="4" height="2"/>'
SEGMENT_MARKS: dict[str, tuple[str, int]] = {
    "production": ("", 0),
    "live": (_DOTS, 0),
    "partly-live": (_STRIPE_UP, 45),
    "testing": (_STRIPE_ACROSS, 0),
    "planned": (_STRIPE_UP, 0),
    "research": (_GRID, 0),
    "none": (_CHECKER, 0),
    "not-covered": (_STRIPE_UP, -45),
    "na": (_DASHES, 0),
    "not-recorded": (_GRID, 45),
    "count": ("", 0),
}
STRIP_STATES = {"done": "", "planned": "planned"}  # a dated item's state and the word shown after its text

# A bar's edges fall on whole thousandths of the track, written as percentages: the bar SVG has no viewBox, so its
# units stay pixels and the 8-pixel pattern tiles are never stretched out of shape.
TRACK_UNITS = 1000
VIEW_WIDTH = 1000  # user units of the dated strip's viewBox
STRIP_HEIGHT = 24
STRIP_MARK_WIDTH = 8
_MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


@dataclass(frozen=True)
class Segment:
    level: str  # a LEGEND level key, "not-recorded", or "count" (the single-colour bar)
    value: int
    word: str  # what the value counts, shown after it: "3 Production"


@dataclass(frozen=True)
class Bar:
    label: str
    segments: list[Segment]
    href: str | None = None  # the label links here when given
    note: str | None = None  # a short remark shown after the numbers, such as "not counted in the level"


def bar_chart(caption: str, rows: list[Bar], unit: str) -> str:
    """One bar per row, each of a single segment, its number shown as "<value> <unit>" (zero included)."""
    if not rows:
        return ""
    return _figure("chart chart-bars", caption, rows, lambda bar: _single_numbers(bar, unit))


def stacked_chart(caption: str, rows: list[Bar], total_label: str) -> str:
    """One bar per row, its segments stacked in level order; the text gives the total, then each non-zero segment."""
    if not rows:
        return ""
    return _figure("chart chart-stacked", caption, rows, lambda bar: _stacked_numbers(bar, total_label))


def dated_strip(caption: str, items: list[tuple[str, str, str]]) -> str:
    """Dated milestones, oldest first: (ISO date, full or partial; the item's HTML text; state "done" or "planned").
    The list carries each date, text and state; the aria-hidden strip above it places them on a time line."""
    if not items:
        return ""
    for _, _, state in items:
        if state not in STRIP_STATES:
            raise ValueError(f"dated_strip state {state!r} is not one of {', '.join(STRIP_STATES)}")
    ordered = sorted(items, key=lambda item: item[0])
    first, last = _date_position(ordered[0][0]), _date_position(ordered[-1][0])
    marks = "".join(_strip_mark(_strip_x(_date_position(when), first, last), state) for when, _, state in ordered)
    axis = (
        f'<svg class="chart-strip-axis" viewBox="0 0 {VIEW_WIDTH} {STRIP_HEIGHT}" preserveAspectRatio="none" '
        f'aria-hidden="true" focusable="false"><rect class="chart-strip-line" y="{STRIP_HEIGHT // 2 - 1}" '
        f'width="{VIEW_WIDTH}" height="2"/>{marks}</svg>'
    )
    listed = "".join(
        f'<li class="strip-{state}"><time datetime="{esc(when)}">{esc(_shown_date(when))}</time> {text}'
        + (f' <span class="strip-state">({STRIP_STATES[state]})</span>' if STRIP_STATES[state] else "")
        + "</li>"
        for when, text, state in ordered
    )
    return (f'<figure class="chart chart-strip"><figcaption>{esc(caption)}</figcaption>{axis}'
            f'<ol class="chart-strip-items">{listed}</ol></figure>\n')


# --- inside: bars ----------------------------------------------------------------------------------------------


def _figure(classes: str, caption: str, rows: list[Bar], numbers: Callable[[Bar], str]) -> str:
    for bar in rows:
        for segment in bar.segments:
            if segment.level not in SEGMENT_MARKS:
                raise ValueError(f"segment level {segment.level!r} is not one of {', '.join(SEGMENT_MARKS)}")
    pattern_prefix = _pattern_prefix(caption, rows)
    largest = max([_total(bar) for bar in rows] + [1])
    used = {segment.level for bar in rows for segment in bar.segments if segment.value}
    items = "".join(
        f'<li class="chart-item"><span class="chart-item-label">{_label(bar)}</span>'
        f"{_bar_svg(bar, largest, pattern_prefix)}"
        f'<span class="chart-numbers">{numbers(bar)}{_note(bar)}</span></li>'
        for bar in rows
    )
    return (f'<figure class="{classes}"><figcaption>{esc(caption)}</figcaption>{_patterns(pattern_prefix, used)}'
            f'<ul class="chart-list">{items}</ul></figure>\n')


def _pattern_prefix(caption: str, rows: list[Bar]) -> str:
    """Pattern ids unique to this chart, so several charts on one page never share an id; the same chart gets the
    same ids on every build."""
    digest = hashlib.sha256(repr((caption, rows)).encode("utf-8")).hexdigest()[:10]
    return f"chart-{digest}"


def _patterns(prefix: str, levels: set[str]) -> str:
    tiles = "".join(
        f'<pattern id="{prefix}-{level}" width="{_TILE}" height="{_TILE}" patternUnits="userSpaceOnUse"'
        + (f' patternTransform="rotate({rotation})"' if rotation else "")
        + f'><g class="chart-mark lvl-{level}">{marks}</g></pattern>'
        for level, (marks, rotation) in SEGMENT_MARKS.items()
        if level in levels and marks
    )
    return f'<svg class="chart-defs" aria-hidden="true" focusable="false"><defs>{tiles}</defs></svg>' if tiles else ""


def _total(bar: Bar) -> int:
    return sum(segment.value for segment in bar.segments)


def _in_level_order(bar: Bar) -> list[Segment]:
    order = list(SEGMENT_MARKS)
    return sorted((segment for segment in bar.segments if segment.value), key=lambda segment: order.index(segment.level))


def _bar_svg(bar: Bar, largest: int, pattern_prefix: str) -> str:
    """The row's bar: each segment a coloured rect and, for a patterned level, its marks over it. Edges are rounded
    to whole track units from the running total, so the segments meet and the bar is proportional to the largest row;
    a non-zero segment is at least one unit wide."""
    shapes, running, start = [], 0, 0
    for segment in _in_level_order(bar):
        running += segment.value
        end = max(start + 1, round(running * TRACK_UNITS / largest))
        place = f'x="{_percent(start)}" width="{_percent(end - start)}" height="100%"'
        shapes.append(f'<rect class="chart-seg lvl-{segment.level}" {place}/>')
        if SEGMENT_MARKS[segment.level][0]:
            shapes.append(f'<rect class="chart-seg-marks" {place} fill="url(#{pattern_prefix}-{segment.level})"/>')
        start = end
    return f'<svg class="chart-track" aria-hidden="true" focusable="false">{"".join(shapes)}</svg>'


def _percent(units: int) -> str:
    return f"{units * 100 / TRACK_UNITS:g}%"


def _label(bar: Bar) -> str:
    return f'<a href="{esc(bar.href)}">{esc(bar.label)}</a>' if bar.href else esc(bar.label)


def _note(bar: Bar) -> str:
    return f' <span class="chart-note">({esc(bar.note)})</span>' if bar.note else ""


def _count(value: int) -> str:
    """A count as the tables write it: thousands separated."""
    return f"{value:,}"


def _counted(value: int, unit: str) -> str:
    """A count with its unit, the unit singular for one (`1 logical qubit`, not `1 logical qubits`)."""
    if not unit:
        return _count(value)
    if value == 1 and unit.endswith("s"):
        unit = unit[:-1]
    return f"{_count(value)} {unit}"


def _single_numbers(bar: Bar, unit: str) -> str:
    return esc(_counted(_total(bar), unit))


def _stacked_numbers(bar: Bar, total_label: str) -> str:
    parts = ", ".join(f"{_count(segment.value)} {segment.word}" for segment in _in_level_order(bar))
    total = _counted(_total(bar), total_label)
    return esc(f"{total}: {parts}" if parts else total)


# --- inside: the dated strip -----------------------------------------------------------------------------------


def _date_position(when: str) -> float:
    """A full or partial ISO date as a year with its fraction: "2024-08-13" -> about 2024.6."""
    year = int(when[:4])
    month = int(when[5:7]) if len(when) >= 7 else 1
    day = int(when[8:10]) if len(when) == 10 else 1
    return year + (month - 1) / 12 + (day - 1) / 372


def _strip_x(position: float, first: float, last: float) -> int:
    """A mark's left edge; the marks keep two mark widths from each end, so a planned mark's outline is never cut."""
    margin = 2 * STRIP_MARK_WIDTH
    if last == first:
        return VIEW_WIDTH // 2 - STRIP_MARK_WIDTH // 2
    return margin + round((position - first) * (VIEW_WIDTH - 2 * margin) / (last - first)) - STRIP_MARK_WIDTH // 2


def _strip_mark(x: int, state: str) -> str:
    return (f'<rect class="chart-strip-mark strip-{state}" x="{x}" y="4" width="{STRIP_MARK_WIDTH}" '
            f'height="{STRIP_HEIGHT - 8}"/>')


def _shown_date(when: str) -> str:
    """"2018", "May 2018" or "13 Aug 2024"."""
    if len(when) == 4:
        return when
    month = _MONTHS[int(when[5:7]) - 1]
    return f"{month} {when[:4]}" if len(when) == 7 else f"{int(when[8:10])} {month} {when[:4]}"
