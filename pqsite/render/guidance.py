"""The guidance and regulation page: one row per authority (plan §3.6, guidance item)."""

from __future__ import annotations

from ..sitedata import Site
from .base import PageContext, esc, table_scroll, page, ref_list, text, text_with_refs, time_tag

TITLE = "Guidance and regulation"
# Each column's heading, printed in the heading row and repeated in every cell's `data-label`, which is what names the
# value once the row reads as a card below 40rem (pq-plan73#D47).
AUTHORITY_HEADING = "Authority"
LATEST_HEADING = "Latest"
ALGORITHMS_HEADING = "Algorithms"
HYBRID_HEADING = "Hybrid"
DEADLINES_HEADING = "Deadlines"
DOCUMENTS_HEADING = "Documents"


def render(site: Site) -> dict[str, str]:
    ctx = PageContext("guidance.html")
    if not site.guidance:
        return {ctx.path: page(TITLE, '<p class="notice">The guidance data is coming.</p>', site, ctx)}
    intro = (
        "<p>What standards bodies and governments say about the move to post-quantum cryptography: "
        "the latest publication, the algorithms they accept, their stance on hybrid schemes, and their deadlines.</p>"
    )
    head = "".join(
        f'<th scope="col">{esc(heading)}</th>'
        for heading in (AUTHORITY_HEADING, LATEST_HEADING, ALGORITHMS_HEADING, HYBRID_HEADING, DEADLINES_HEADING,
                        DOCUMENTS_HEADING)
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
    documents_cell = f"<ul>{documents}</ul>" if documents else ""
    cells = [
        f'<th scope="row" id="g-{esc(item.get("id", ""))}" data-label="{esc(AUTHORITY_HEADING)}">{authority}{country}</th>',
        f'<td data-label="{esc(LATEST_HEADING)}">{latest_cell}</td>',
        f'<td data-label="{esc(ALGORITHMS_HEADING)}">{text(item.get("algorithms", ""), site, ctx)}</td>',
        f'<td data-label="{esc(HYBRID_HEADING)}">{text(item.get("hybrid", ""), site, ctx)}</td>',
        f'<td data-label="{esc(DEADLINES_HEADING)}">{text(item.get("deadlines", ""), site, ctx)}</td>',
        f'<td data-label="{esc(DOCUMENTS_HEADING)}">{documents_cell}</td>',
    ]
    return "<tr>" + "".join(cells) + "</tr>"
