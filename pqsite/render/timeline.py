"""The news timeline: dated events, newest first, in four periods (pq-roadmap-site-v3 D36, timeline.md §6).

Each period is an `<h2>`; inside it the events are grouped by month (`<h3 id="m-YYYY-MM">`), except before 2025,
where they are grouped by year (`<h3 id="y-YYYY">`). `event_anchor(date)` gives the group anchor of an event; the
Search page uses it too, so its links and the page's anchors cannot drift apart.

Every event shows its topic after its date (pq-readability-nav#D15). A month with more than `SPLIT_ABOVE` events is
split under one `<h4 id="m-YYYY-MM-<topic>">` per topic present, with a jump line under its heading (#D16); the month
anchor stays. A chart of events per month since January 2025 sits between the intro and the period nav (#D20).
"""

from __future__ import annotations

from datetime import date
from itertools import groupby

from ..sitedata import CATEGORY_TITLES, TIMELINE_TOPICS, Site
from .base import PageContext, esc, page, ref_list, text_with_refs, time_tag
from .charts import Bar, Segment, bar_chart

TITLE = "Timeline"

# Before this date, events are grouped by year; from it on, by month (a timeline date from 2025 on carries a month).
MONTHS_FROM = "2025"

# A month with more events than this is split by topic (pq-readability-nav#D16).
SPLIT_ABOVE = 15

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
            label = group_label(str(group_events[0].get("date", "")))
            groups.append(f'<h3 id="{esc(group)}">{esc(label)}</h3>\n' + _group_body(group, group_events, site, ctx))
        sections.append(f'<h2 id="{esc(anchor)}">{esc(heading)}</h2>\n' + "\n".join(groups))
    links = " · ".join(f'<a href="#{esc(anchor)}">{esc(heading)}</a>' for anchor, heading in present)
    intro = (
        "<p>Announcements, standards and advisories on the post-quantum migration, newest first. "
        "“Before 2025” keeps only the history needed to read the present.</p>\n"
        f"{_months_chart(events)}"
        f'<nav class="timeline-periods" aria-label="Periods"><p>{links}</p></nav>'
    )
    return {ctx.path: page(TITLE, "\n".join([intro, *sections, ref_list(site, ctx)]), site, ctx)}


def _group_body(group: str, group_events: list[dict], site: Site, ctx: PageContext) -> str:
    """A group's events as one list; a busy month as one `<h4>` and list per topic present, in TIMELINE_TOPICS
    order, under a jump line to them (pq-readability-nav#D16)."""
    if len(group_events) <= SPLIT_ABOVE or not group.startswith("m-"):
        return _event_list(group_events, site, ctx)
    by_topic = {topic: [event for event in group_events if event.get("topic") == topic] for topic in TIMELINE_TOPICS}
    present = [(topic, events) for topic, events in by_topic.items() if events]
    jumps = " · ".join(
        f'<a href="#{esc(group)}-{esc(topic)}">{esc(TIMELINE_TOPICS[topic])}</a> ({len(events)})' for topic, events in present
    )
    parts = [f'<p class="timeline-jump">{len(group_events)} events. By topic: {jumps}</p>']
    for topic, events in present:
        parts.append(f'<h4 id="{esc(group)}-{esc(topic)}">{esc(TIMELINE_TOPICS[topic])}</h4>\n' + _event_list(events, site, ctx))
    return "\n".join(parts)


def _event_list(events: list[dict], site: Site, ctx: PageContext) -> str:
    items = "\n".join(_event(event, site, ctx) for event in events)
    return f'<ol class="timeline">\n{items}\n</ol>'


def _months_chart(events: list[dict]) -> str:
    """Events per month from January 2025 to the newest month, oldest first, zero months included (#D20). A month
    with events links to its heading; a month with none is plain text."""
    per_month: dict[str, int] = {}
    for event in events:
        when = str(event.get("date", ""))
        if when >= MONTHS_FROM:
            per_month[when[:7]] = per_month.get(when[:7], 0) + 1
    if not per_month:
        return ""
    newest = max(per_month)
    year, month, rows = int(MONTHS_FROM), 1, []
    while f"{year:04d}-{month:02d}" <= newest:
        key = f"{year:04d}-{month:02d}"
        count = per_month.get(key, 0)
        rows.append(Bar(label=_month_year(key), segments=[Segment("count", count, "events")],
                        href=f"#{event_anchor(key)}" if count else None))
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    chart = bar_chart(f"Events per month since {_month_year(MONTHS_FROM + '-01')}", rows, "")
    return f'<div class="timeline-months">{chart}</div>\n'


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
    topic = TIMELINE_TOPICS.get(event.get("topic", ""), "")
    topic_word = f' <span class="event-topic">{esc(topic)}</span>' if topic else ""
    return f'<li>{event_date(str(event.get("date", "")))}{topic_word} <strong>{esc(event.get("who", ""))}</strong>: {what}{about}</li>'
