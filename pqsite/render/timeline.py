"""The news timeline: dated events, newest first, in four periods (pq-roadmap-site-v3 D36, timeline.md §6).

Each period is an `<h2>`; inside it the events are grouped by month (`<h3 id="m-YYYY-MM">`), except before 2025,
where they are grouped by year (`<h3 id="y-YYYY">`). `event_anchor(date)` gives the group anchor of an event; the
Search page uses it too, so its links and the page's anchors cannot drift apart.
"""

from __future__ import annotations

from datetime import date
from itertools import groupby

from ..sitedata import CATEGORY_TITLES, Site
from .base import PageContext, esc, page, ref_list, text_with_refs, time_tag

TITLE = "Timeline"

# Before this date, events are grouped by year; from it on, by month (a timeline date from 2025 on carries a month).
MONTHS_FROM = "2025"

# (anchor, heading, first date in the period, first date after it), newest first. ISO dates, full or partial,
# compare correctly as strings: "2026-06-30" < "2026-07" <= "2026-07-01".
PERIODS = (
    ("p-2026-h2", "July–December 2026", "2026-07", "2027"),
    ("p-2026-h1", "January–June 2026", "2026", "2026-07"),
    ("p-2025", "2025", "2025", "2026"),
    ("p-before-2025", "Before 2025", "", "2025"),
)


def event_anchor(iso: str) -> str:
    """The anchor of an event's group on timeline.html: `m-YYYY-MM` from 2025 on, `y-YYYY` before."""
    iso = str(iso or "")
    return f"y-{iso[:4]}" if iso < MONTHS_FROM else f"m-{iso[:7]}"


def period_of(iso: str) -> str:
    """The anchor of the period an event belongs to; ValueError if it falls in none."""
    for anchor, _heading, start, end in PERIODS:
        if start <= iso < end:
            return anchor
    raise ValueError(f"timeline date {iso!r} falls in no period of PERIODS")


def group_label(iso: str) -> str:
    """'December 2026' for a month group, '2024' for a year group."""
    return iso[:4] if iso < MONTHS_FROM else _month_year(iso)


def render(site: Site) -> dict[str, str]:
    ctx = PageContext("timeline.html")
    if not site.timeline:
        return {ctx.path: page(TITLE, '<p class="notice">The timeline data is coming.</p>', site, ctx)}
    events = sorted(site.timeline, key=lambda event: str(event.get("date", "")), reverse=True)
    by_period: dict[str, list[dict]] = {}
    for event in events:
        by_period.setdefault(period_of(str(event.get("date", ""))), []).append(event)
    present = [(anchor, heading) for anchor, heading, _start, _end in PERIODS if by_period.get(anchor)]
    sections = []
    for anchor, heading in present:
        groups = []
        for group, group_events in groupby(by_period[anchor], key=lambda event: event_anchor(str(event.get("date", "")))):
            group_events = list(group_events)
            items = "\n".join(_event(event, site, ctx) for event in group_events)
            label = group_label(str(group_events[0].get("date", "")))
            groups.append(f'<h3 id="{esc(group)}">{esc(label)}</h3>\n<ol class="timeline">\n{items}\n</ol>')
        sections.append(f'<h2 id="{esc(anchor)}">{esc(heading)}</h2>\n' + "\n".join(groups))
    links = " · ".join(f'<a href="#{esc(anchor)}">{esc(heading)}</a>' for anchor, heading in present)
    intro = (
        "<p>Announcements, standards and advisories on the post-quantum migration, newest first. "
        "“Before 2025” keeps only the history needed to read the present.</p>\n"
        f'<nav class="timeline-periods" aria-label="Periods"><p>{links}</p></nav>'
    )
    return {ctx.path: page(TITLE, "\n".join([intro, *sections, ref_list(site, ctx)]), site, ctx)}


def event_date(iso: str) -> str:
    """A `<time>` tag; a partial date reads "November 1994" or "2018"."""
    if len(iso) == 7:
        return f'<time datetime="{esc(iso)}">{esc(_month_year(iso))}</time>'
    if len(iso) == 4:
        return f'<time datetime="{esc(iso)}">{esc(iso)}</time>'
    return time_tag(iso)


def _month_year(iso: str) -> str:
    return f"{date(int(iso[:4]), int(iso[5:7]), 1).strftime('%B')} {iso[:4]}"


def _event(event: dict, site: Site, ctx: PageContext) -> str:
    what = text_with_refs({"text": event.get("what", ""), "refs": event.get("refs", [])}, site, ctx)
    categories = ", ".join(
        f'<a href="{ctx.link(f"{category_id}.html")}">{esc(CATEGORY_TITLES[category_id])}</a>'
        for category_id in event.get("categories", [])
        if category_id in CATEGORY_TITLES
    )
    about = f' <span class="muted">· {categories}</span>' if categories else ""
    return f'<li>{event_date(str(event.get("date", "")))} <strong>{esc(event.get("who", ""))}</strong>: {what}{about}</li>'
