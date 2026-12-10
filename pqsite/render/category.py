"""The category pages, one renderer generic over each category's `layers` (plan §3.6, §3.7)."""

from __future__ import annotations

from ..sitedata import CATEGORY_TITLES, Site
from .base import (
    PageContext, esc, external_link, legend_line, page, ref_list, status_badge, text, text_with_refs, time_tag,
)

LAYER_LABELS = {
    "accounts": "Accounts",
    "consensus": "Consensus",
    "status": "Status",
    "integrity": "Device integrity",
    "channel": "Channel",
    "coin-keys": "Coin keys (PQ signing)",
}


def render(site: Site) -> dict[str, str]:
    return {f"{category_id}.html": _category_page(category_id, site) for category_id in CATEGORY_TITLES}


def _category_page(category_id: str, site: Site) -> str:
    ctx = PageContext(f"{category_id}.html")
    category = site.categories.get(category_id)
    title = (category or {}).get("title") or CATEGORY_TITLES[category_id]
    if category is None:
        body = '<p class="notice">The data for this category is coming.</p>'
        return page(title, body, site, ctx)
    sections = [
        _intro(category.get("intro", ""), site, ctx),
        f'<p class="as-of">Data as of {time_tag(category.get("as_of", ""))}.</p>',
        legend_line(ctx),
        _status_table(category, site, ctx),
        _details(category, site, ctx),
        _item_list("Gaps", "gaps", category.get("gaps", []), site, ctx),
        _item_list("What holders and integrators should check", "takeaways", category.get("takeaways", []), site, ctx),
        ref_list(site, ctx),
    ]
    return page(title, "\n".join(section for section in sections if section), site, ctx)


def _intro(intro: str | list[str], site: Site, ctx: PageContext) -> str:
    """One paragraph, or a lead paragraph and a list of the rest (pq-roadmap-site-v2 §3.2, D14)."""
    if isinstance(intro, str):
        return f"<p>{text(intro, site, ctx)}</p>"
    lead, rest = (intro[0], intro[1:]) if intro else ("", [])
    listing = "<ul class=\"intro-list\">" + "".join(f"<li>{text(item, site, ctx)}</li>" for item in rest) + "</ul>" if rest else ""
    return f'<p class="lead">{text(lead, site, ctx)}</p>{listing}'


def _status_table(category: dict, site: Site, ctx: PageContext) -> str:
    layers = category.get("layers", [])
    entries = category.get("entries", [])
    show_today = any(entry.get("today") for entry in entries)
    headings = ["Name"] + [LAYER_LABELS.get(layer, layer.replace("-", " ").capitalize()) for layer in layers]
    headings += ["PQ schemes"] + (["Signatures today"] if show_today else []) + ["Next milestone"]
    head = "".join(f'<th scope="col">{esc(heading)}</th>' for heading in headings)
    rows = "\n".join(_status_row(entry, layers, show_today, site, ctx) for entry in entries)
    caption = f"Post-quantum status of {esc(category.get('title', ''))}"
    return (
        f'<div class="table-scroll"><table class="status-table">\n<caption>{caption}</caption>\n'
        f"<thead><tr>{head}</tr></thead>\n<tbody>\n{rows}\n</tbody>\n</table></div>"
    )


def _status_row(entry: dict, layers: list[str], show_today: bool, site: Site, ctx: PageContext) -> str:
    cells = [_name_cell(entry)]
    cells += [_layer_cell((entry.get("layers") or {}).get(layer), site, ctx) for layer in layers]
    cells.append(f"<td>{_algorithm_links(entry.get('schemes', []), 'none', site, ctx)}{_params(entry)}</td>")
    if show_today:
        # An empty `today` means the source does not say, not that the entry uses no signature.
        cells.append(f"<td>{_algorithm_links(entry.get('today', []), 'not stated', site, ctx)}</td>")
    cells.append(f"<td>{_milestone(entry.get('milestone'), site, ctx)}</td>")
    return "<tr>" + "".join(cells) + "</tr>"


def _name_cell(entry: dict) -> str:
    name = external_link(entry.get("url", ""), esc(entry.get("name", entry.get("id", ""))))
    kind = f'<br><span class="kind-of">{esc(entry["kind"])}</span>' if entry.get("kind") else ""
    details = f' <a class="to-details" href="#e-{esc(entry.get("id", ""))}">details</a>'
    return f'<th scope="row">{name}{kind}{details}</th>'


def _layer_cell(cell: dict | None, site: Site, ctx: PageContext) -> str:
    if not cell:
        return '<td><span class="muted">not recorded</span></td>'
    return f'<td>{status_badge(cell.get("level", ""))}<br>{text_with_refs(cell, site, ctx)}</td>'


def _algorithm_links(algo_ids: list[str], when_empty: str, site: Site, ctx: PageContext) -> str:
    links = [
        f'<a href="{ctx.link(f"algorithms/{esc(algo_id)}.html")}">{esc(site.algorithms.get(algo_id, {}).get("name", algo_id))}</a>'
        for algo_id in algo_ids
    ]
    return ", ".join(links) if links else f'<span class="muted">{esc(when_empty)}</span>'


def _params(entry: dict) -> str:
    return f'<br><span class="params">{esc(entry["params"])}</span>' if entry.get("params") else ""


def _milestone(milestone: dict | None, site: Site, ctx: PageContext) -> str:
    if not milestone:
        return '<span class="muted">none published</span>'
    when = f' <span class="when">({esc(milestone["date"])})</span>' if milestone.get("date") else ""
    return text_with_refs(milestone, site, ctx) + when


def _details(category: dict, site: Site, ctx: PageContext) -> str:
    sections = [_entry_details(entry, site, ctx) for entry in category.get("entries", [])]
    return "<h2>Details</h2>\n" + "\n".join(sections) if sections else ""


def _entry_details(entry: dict, site: Site, ctx: PageContext) -> str:
    items = "".join(f"<li>{text_with_refs(detail, site, ctx)}</li>" for detail in entry.get("details", []))
    listing = f"<ul>{items}</ul>" if items else ""
    return (
        f'<section class="entry" id="e-{esc(entry.get("id", ""))}">'
        f'<h3>{esc(entry.get("name", ""))}</h3>'
        f'<p class="as-of">As of {time_tag(entry.get("as_of", ""))}.</p>{listing}</section>'
    )


def _item_list(heading: str, anchor: str, items: list[dict], site: Site, ctx: PageContext) -> str:
    if not items:
        return ""
    listing = "".join(f"<li>{text_with_refs(item, site, ctx)}</li>" for item in items)
    return f'<h2 id="{anchor}">{esc(heading)}</h2>\n<ul>{listing}</ul>'
