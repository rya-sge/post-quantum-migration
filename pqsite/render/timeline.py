"""The news timeline: dated events, newest first, grouped by month (plan §3.6, timeline item)."""

from __future__ import annotations

from itertools import groupby

from ..sitedata import CATEGORY_TITLES, Site
from .base import PageContext, esc, page, ref_list, text_with_refs, time_tag

TITLE = "Timeline"


def render(site: Site) -> dict[str, str]:
    ctx = PageContext("timeline.html")
    if not site.timeline:
        return {ctx.path: page(TITLE, '<p class="notice">The timeline data is coming.</p>', site, ctx)}
    events = sorted(site.timeline, key=lambda event: str(event.get("date", "")), reverse=True)
    months = []
    for month, month_events in groupby(events, key=lambda event: str(event.get("date", ""))[:7]):
        items = "\n".join(_event(event, site, ctx) for event in month_events)
        months.append(f'<h2 id="m-{esc(month)}">{esc(month or "Undated")}</h2>\n<ol class="timeline">\n{items}\n</ol>')
    intro = "<p>Announcements, standards and advisories on the post-quantum migration, newest first.</p>"
    return {ctx.path: page(TITLE, "\n".join([intro, *months, ref_list(site, ctx)]), site, ctx)}


def _event(event: dict, site: Site, ctx: PageContext) -> str:
    what = text_with_refs({"text": event.get("what", ""), "refs": event.get("refs", [])}, site, ctx)
    categories = ", ".join(
        f'<a href="{ctx.link(f"{category_id}.html")}">{esc(CATEGORY_TITLES[category_id])}</a>'
        for category_id in event.get("categories", [])
        if category_id in CATEGORY_TITLES
    )
    about = f' <span class="muted">· {categories}</span>' if categories else ""
    return f'<li>{time_tag(str(event.get("date", "")))} <strong>{esc(event.get("who", ""))}</strong>: {what}{about}</li>'
