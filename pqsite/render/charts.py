"""Graphs made by the build: the one entry every page uses for a chart (pq-readability-nav#D9, #D22).

A page passes rows and words, never SVG. Each chart is a `<figure>` whose text carries every number; the inline SVG
bars beside that text are aria-hidden pictures of the same numbers. Fills come from CSS classes (no `style`
attribute, log D151), with a pattern per level so that colour is never the only cue (log D92); `level_textures`
holds those patterns, which the legend's key shows as well. The Algorithms size chart (`algorithms.py`) keeps its
own markup.

A stacked chart's segment may name a filter group (`Segment.group`, log D241). Its number and word are then wrapped
in a `chart-count` span carrying that group, and `site.js` turns the span into a button over the page's table. The
words read the same without the script, so the figure never shows a control a reader cannot use.
"""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass, field
from datetime import date
from typing import Callable

from .base import esc
from .level_textures import SEGMENT_MARKS, pattern_defs, textured_rect

STRIP_STATES = {"done": "", "planned": "planned"}  # a dated item's state and the word shown after its text

# A bar's edges fall on whole thousandths of the track, written as percentages: the bar SVG has no viewBox, so its
# units stay pixels and the 8-pixel pattern tiles are never stretched out of shape.
TRACK_UNITS = 1000

# The dated strip is drawn the same way, in pixels across a percentage track, so its marks, ticks and labels keep
# their shape at every screen width (log D223). Heights are pixels of the strip itself.
STRIP_MARK_WIDTH = 8
STRIP_MARK_HEIGHT = 10
STRIP_AXIS_HEIGHT = 22  # the year labels and the time line, above the first row of marks
STRIP_ROW_HEIGHT = 22  # a row: a mark and the number under it
STRIP_YEAR_BASELINE = 11  # where a year label and the "today" label sit, above the line
STRIP_NUMBER_BASELINE = 9  # a mark's number, below the mark
STRIP_EDGE_PERCENT = 4  # kept free at both ends, so the first and last marks and numbers never clip
STRIP_NARROWEST_TRACK = 360  # the strip's width in pixels on the narrowest screen the site is checked at (390 px)
# Two marks of one row keep 14 px between their centres: the widest thing drawn at a mark is not the 8-pixel mark
# but its two-digit number, about 12 px at 10 px type, and two numbers that touch read as one.
STRIP_LEAST_GAP_PERCENT = 100 * 14 / STRIP_NARROWEST_TRACK
STRIP_MOST_TICKS = 8  # year labels, before the step grows
STRIP_LABEL_GAP_PERCENT = 100 * 28 / STRIP_NARROWEST_TRACK  # "today" and a year label, before one hides the other
_MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


@dataclass(frozen=True)
class Segment:
    level: str  # a LEGEND level key, "not-recorded", or "count" (the single-colour bar)
    value: int
    word: str  # what the value counts, shown after it: "3 Production"
    # The filter group this segment's rows form, when the page has a table to filter (log D241). It is kept out of
    # the repr on purpose: `_pattern_prefix` hashes the repr to name this chart's patterns, and the group changes
    # none of them. Putting it in would have renamed the patterns of every chart on the site, including the ones that
    # offer no filter at all.
    group: str | None = field(default=None, repr=False)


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


def dated_strip(caption: str, items: list[tuple[str, str, str]], today: date | None = None) -> str:
    """Dated milestones, oldest first: (ISO date, full or partial; the item's HTML text; state "done" or "planned").

    The list carries each date, text and state; the aria-hidden strip above it places them on a time line, with a
    year axis to read a position against, a labelled line at today, and a number on each mark that is the number
    the list gives the same item. Marks too close to tell apart take the next row down rather than hiding one another
    (log D223); nothing is dropped and nothing is drawn over.
    """
    if not items:
        return ""
    for _, _, state in items:
        if state not in STRIP_STATES:
            raise ValueError(f"dated_strip state {state!r} is not one of {', '.join(STRIP_STATES)}")
    ordered = sorted(items, key=lambda item: item[0])
    first, last = _date_position(ordered[0][0]), _date_position(ordered[-1][0])
    places = [_strip_percent(_date_position(when), first, last) for when, _, _ in ordered]
    rows = _rows_without_overlap(places)
    marks = "".join(_strip_mark(number, place, row, state)
                    for number, (place, row, (_, _, state)) in enumerate(zip(places, rows, ordered), start=1))
    height = STRIP_AXIS_HEIGHT + (max(rows) + 1) * STRIP_ROW_HEIGHT
    now = _today_place(today or date.today(), first, last)
    axis = (
        f'<svg class="chart-strip-axis" height="{height}" aria-hidden="true" focusable="false">'
        f"{_year_ticks(first, last, height, now)}"
        f'<rect class="chart-strip-line" y="{STRIP_AXIS_HEIGHT - 2}" width="100%" height="2"/>'
        f"{_today_line(now, height)}{marks}</svg>"
    )
    listed = "".join(
        f'<li class="strip-{state}"><span class="strip-number">{number}</span> '
        f'<time datetime="{esc(when)}">{esc(_shown_date(when))}</time> {text}'
        + (f' <span class="strip-state">({STRIP_STATES[state]})</span>' if STRIP_STATES[state] else "")
        + "</li>"
        for number, (when, text, state) in enumerate(ordered, start=1)
    )
    said = _strip_caption(caption, any(state == "planned" for _, _, state in ordered), now is not None)
    return (f'<figure class="chart chart-strip"><figcaption>{esc(said)}</figcaption>{axis}'
            f'<ol class="chart-strip-items">{listed}</ol></figure>\n')


def _strip_caption(caption: str, any_planned: bool, today_drawn: bool) -> str:
    """The caller's words about the data, then the key to the drawing: what the strip actually drew, and nothing
    else. The key belongs to the figure's own words rather than a second box of symbols beside it (log D210)."""
    drawn = ["each mark carries the number its milestone has in the list"]
    if any_planned:
        drawn.append("a planned date is drawn as an outline")
    if today_drawn:
        drawn.append("the line marked today separates what has happened from what has not")
    if len(drawn) == 1:
        said = drawn[0]
    elif len(drawn) == 2:
        said = f"{drawn[0]} and {drawn[1]}"
    else:
        said = f"{', '.join(drawn[:-1])}, and {drawn[-1]}"
    return f"{caption}. On the time line above, {said}."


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
    return (f'<figure class="{classes}"><figcaption>{esc(caption)}</figcaption>{pattern_defs(pattern_prefix, used)}'
            f'<ul class="chart-list">{items}</ul></figure>\n')


def _pattern_prefix(caption: str, rows: list[Bar]) -> str:
    """Pattern ids unique to this chart, so several charts on one page never share an id; the same chart gets the
    same ids on every build."""
    digest = hashlib.sha256(repr((caption, rows)).encode("utf-8")).hexdigest()[:10]
    return f"chart-{digest}"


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
        shapes.append(textured_rect(segment.level, pattern_prefix, place))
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
    parts = ", ".join(_segment_count(segment) for segment in _in_level_order(bar))
    total = esc(_counted(_total(bar), total_label))
    return f"{total}: {parts}" if parts else total


def _segment_count(segment: Segment) -> str:
    """One segment's number and word. A segment that names a filter group carries it, so the script can make this
    text a control over the page's table (log D241); the text itself reads the same without the script, which is why
    the group goes on a span of plain words rather than on a button the build would have to hide."""
    words = esc(f"{_count(segment.value)} {segment.word}")
    if not segment.group:
        return words
    return f'<span class="chart-count" data-filter="{esc(segment.group)}">{words}</span>'


# --- inside: the dated strip -----------------------------------------------------------------------------------


def _date_position(when: str) -> float:
    """A full or partial ISO date as a year with its fraction: "2024-08-13" -> about 2024.6."""
    year = int(when[:4])
    month = int(when[5:7]) if len(when) >= 7 else 1
    day = int(when[8:10]) if len(when) == 10 else 1
    return year + (month - 1) / 12 + (day - 1) / 372


def _strip_percent(position: float, first: float, last: float) -> float:
    """Where a date sits across the track, as a percentage of the strip's own width.

    Percentages, not the user units of a viewBox: the strip is drawn at the width it is given, so a mark keeps its
    8 pixels and the year labels their shape on a phone as on a wide screen. The ends keep `STRIP_EDGE_PERCENT`
    free, so the first and last marks and their numbers are never cut."""
    track = 100 - 2 * STRIP_EDGE_PERCENT
    if last == first:
        return 50.0
    return STRIP_EDGE_PERCENT + (position - first) * track / (last - first)


def _rows_without_overlap(places: list[float]) -> list[int]:
    """The row each mark is drawn on: the first row whose last mark is far enough to the left to leave it readable.

    Two dates eight days apart drew one mark over another and the strip silently showed nine events for ten (the
    maintainer's report, log D223). A mark takes the next row down instead, so every item keeps its true position
    and stays its own mark. Rows are reused as soon as there is room, so a strip grows only where it is crowded."""
    rows: list[float] = []
    chosen = []
    for place in places:
        for row, last_place in enumerate(rows):
            if place - last_place >= STRIP_LEAST_GAP_PERCENT:
                rows[row] = place
                chosen.append(row)
                break
        else:
            rows.append(place)
            chosen.append(len(rows) - 1)
    return chosen


def _strip_mark(number: int, place: float, row: int, state: str) -> str:
    """One mark, centred on its date, with the number the list gives the same item written under it."""
    top = STRIP_AXIS_HEIGHT + row * STRIP_ROW_HEIGHT
    return (
        f'<rect class="chart-strip-mark strip-{state}" x="{place:g}%" y="{top}" width="{STRIP_MARK_WIDTH}" '
        f'height="{STRIP_MARK_HEIGHT}" transform="translate(-{STRIP_MARK_WIDTH // 2} 0)"/>'
        f'<text class="chart-strip-number" x="{place:g}%" y="{top + STRIP_MARK_HEIGHT + STRIP_NUMBER_BASELINE}" '
        f'text-anchor="middle">{number}</text>'
    )


def _year_ticks(first: float, last: float, height: int, now: float | None) -> str:
    """A tick and a year above it at every step of `_tick_step` years, so a mark has a position a reader can name.

    A year keeps its tick but loses its label when the "today" label would be written over it: two words in one
    place read as neither, and today is the one a reader cannot work out from the list."""
    step = _tick_step(last - first)
    year = math.ceil(first / step) * step
    ticks = []
    while year <= last:
        place = _strip_percent(year, first, last)
        label = (
            ""
            if now is not None and abs(place - now) < STRIP_LABEL_GAP_PERCENT
            else f'<text class="chart-strip-year" x="{place:g}%" y="{STRIP_YEAR_BASELINE}" text-anchor="middle">{year}</text>'
        )
        ticks.append(
            f'<rect class="chart-strip-tick" x="{place:g}%" y="{STRIP_AXIS_HEIGHT - 2}" width="1" '
            f'height="{height - STRIP_AXIS_HEIGHT + 2}"/>{label}'
        )
        year += step
    return "".join(ticks)


def _tick_step(years: float) -> int:
    """The year step that gives at most `STRIP_MOST_TICKS` labels: 1, 2, 5, 10, 20 and so on.

    Both ends of the span are labelled, so a span of `years` at this step carries one label more than it has steps."""
    for step in (1, 2, 5, 10, 20, 25, 50, 100):
        if years / step + 1 <= STRIP_MOST_TICKS:
            return step
    return 200


def _today_place(today: date, first: float, last: float) -> float | None:
    """Where today sits across the track, or nothing when it falls outside the dates shown: a line on an end of the
    track reads as a milestone rather than as now."""
    place = _date_position(today.isoformat())
    return _strip_percent(place, first, last) if first < place < last else None


def _today_line(now: float | None, height: int) -> str:
    """A line at today, labelled, so a reader sees which marks are behind us and which are ahead."""
    if now is None:
        return ""
    return (
        f'<rect class="chart-strip-today" x="{now:g}%" y="{STRIP_AXIS_HEIGHT - 2}" width="2" '
        f'height="{height - STRIP_AXIS_HEIGHT + 2}"/>'
        f'<text class="chart-strip-today-label" x="{now:g}%" y="{STRIP_YEAR_BASELINE}" text-anchor="middle">today</text>'
    )


def _shown_date(when: str) -> str:
    """"2018", "May 2018" or "13 Aug 2024"."""
    if len(when) == 4:
        return when
    month = _MONTHS[int(when[5:7]) - 1]
    return f"{month} {when[:4]}" if len(when) == 7 else f"{int(when[8:10])} {month} {when[:4]}"
