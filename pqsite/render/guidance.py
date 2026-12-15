"""The guidance and regulation page: one row per authority (plan §3.6, guidance item)."""

from __future__ import annotations

from ..sitedata import Site
from .base import PageContext, esc, table_scroll, page, ref_list, text, text_with_refs, time_tag

TITLE = "Guidance and regulation"


def render(site: Site) -> dict[str, str]:
    ctx = PageContext("guidance.html")
    if not site.guidance:
        return {ctx.path: page(TITLE, '<p class="notice">The guidance data is coming.</p>', site, ctx)}
    intro = (
        "<p>What standards bodies and governments say about the move to post-quantum cryptography: "
        "the latest publication, the algorithms they accept, their stance on hybrid schemes, and their deadlines.</p>"
    )
    head = "".join(
        f'<th scope="col">{heading}</th>'
        for heading in ("Authority", "Latest", "Algorithms", "Hybrid", "Deadlines", "Documents")
    )
    rows = "\n".join(_row(item, site, ctx) for item in site.guidance)
    table = (
        table_scroll("Guidance by authority") + f'<table class="guidance-table">\n<thead><tr>{head}</tr></thead>\n'
        f"<tbody>\n{rows}\n</tbody>\n</table></div>"
    )
    return {ctx.path: page(TITLE, "\n".join((intro, table, ref_list(site, ctx))), site, ctx)}


def _row(item: dict, site: Site, ctx: PageContext) -> str:
    authority = esc(item.get("authority", ""))
    country = f' <span class="muted">({esc(item["country"])})</span>' if item.get("country") else ""
    latest = item.get("latest") or {}
    latest_cell = text_with_refs(latest, site, ctx) + (f"<br>{time_tag(latest['date'])}" if latest.get("date") else "")
    documents = "".join(f"<li>{text_with_refs(link, site, ctx)}</li>" for link in item.get("links", []))
    cells = [
        f'<th scope="row" id="g-{esc(item.get("id", ""))}">{authority}{country}</th>',
        f"<td>{latest_cell}</td>",
        f"<td>{text(item.get('algorithms', ''), site, ctx)}</td>",
        f"<td>{text(item.get('hybrid', ''), site, ctx)}</td>",
        f"<td>{text(item.get('deadlines', ''), site, ctx)}</td>",
        f"<td><ul>{documents}</ul></td>" if documents else "<td></td>",
    ]
    return "<tr>" + "".join(cells) + "</tr>"
