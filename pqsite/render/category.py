"""The category pages, one renderer generic over each category's `layers` (plan §3.6, §3.7)."""

from __future__ import annotations

import calendar

from ..sitedata import CATEGORY_TITLES, LEGEND, MarketRank, Site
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

# Sort values (pq-roadmap-site-v2 §3.2): a layer level by its rank in the legend, live 1 ... n/a 6.
LEVEL_SORT = {level: position for position, level in enumerate(LEGEND, start=1)}
RANK_CHAINS = "chains"  # the one category ranked by market cap (#D5)
CMC_ATTRIBUTION_URL = "https://coinmarketcap.com/"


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
        legend_line(ctx, provider=bool(category.get("provider"))),
        _status_table(category_id, category, site, ctx),
        _rank_attribution(category_id, site, ctx),
        _see_also(category.get("see_also"), site, ctx),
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


def _market_rank(category_id: str, site: Site) -> MarketRank | None:
    """The ranks shown on this page: only the chains, only once a rank file is in place."""
    return site.market_rank if category_id == RANK_CHAINS else None


def _ordered_entries(entries: list[dict], market_rank: MarketRank | None) -> list[dict]:
    """By market-cap rank, unranked last by name, when ranked; else by name (#D4)."""
    def by_name(entry: dict) -> str:
        return entry.get("name", entry.get("id", "")).casefold()
    if market_rank is None:
        return sorted(entries, key=by_name)
    unranked = len(entries) + 10**9
    return sorted(entries, key=lambda entry: (market_rank.by_entry.get(entry.get("id", ""), unranked), by_name(entry)))


def _sortable_heading(label: str) -> str:
    return f'<th scope="col" data-sortable>{label}</th>'


def _status_table(category_id: str, category: dict, site: Site, ctx: PageContext) -> str:
    layers = category.get("layers", [])
    market_rank = _market_rank(category_id, site)
    entries = _ordered_entries(category.get("entries", []), market_rank)
    show_today = any(entry.get("today") for entry in entries)
    head = ""
    if market_rank:
        head += _sortable_heading(f"Market-cap rank, {esc(market_rank.source)}, {time_tag(market_rank.as_of)}")
    head += _sortable_heading("Name")
    head += "".join(_sortable_heading(esc(LAYER_LABELS.get(layer, layer.replace("-", " ").capitalize()))) for layer in layers)
    head += '<th scope="col">PQ schemes</th>' + ('<th scope="col">Signatures today</th>' if show_today else "")
    head += _sortable_heading("Next milestone")
    rows = "\n".join(_status_row(entry, layers, show_today, market_rank, site, ctx) for entry in entries)
    caption = f"Post-quantum status of {esc(category.get('title', ''))}"
    return (
        f'<div class="table-scroll"><table class="status-table">\n<caption>{caption}</caption>\n'
        f"<thead><tr>{head}</tr></thead>\n<tbody>\n{rows}\n</tbody>\n</table></div>"
    )


def _rank_attribution(category_id: str, site: Site, ctx: PageContext) -> str:
    """CoinMarketCap's required attribution, under the ranked table only (#D5)."""
    if _market_rank(category_id, site) is None:
        return ""
    return f'<p class="attribution">{external_link(CMC_ATTRIBUTION_URL, "Data provided by CoinMarketCap.com")}</p>'


def _status_row(entry: dict, layers: list[str], show_today: bool, market_rank: MarketRank | None, site: Site, ctx: PageContext) -> str:
    cells = []
    if market_rank:
        rank = market_rank.by_entry.get(entry.get("id", ""))
        shown = str(rank) if rank is not None else '<span class="muted">unranked</span>'
        cells.append(f'<td data-sort="{rank if rank is not None else ""}">{shown}</td>')
    cells.append(_name_cell(entry))
    cells += [_layer_cell((entry.get("layers") or {}).get(layer), site, ctx) for layer in layers]
    cells.append(f"<td>{_algorithm_links(entry.get('schemes', []), 'none', site, ctx)}{_params(entry)}</td>")
    if show_today:
        # An empty `today` means the source does not say, not that the entry uses no signature.
        cells.append(f"<td>{_algorithm_links(entry.get('today', []), 'not stated', site, ctx)}</td>")
    milestone = entry.get("milestone")
    cells.append(f'<td data-sort="{esc(_milestone_sort(milestone))}">{_milestone(milestone, site, ctx)}</td>')
    return f'<tr id="row-{esc(entry.get("id", ""))}">' + "".join(cells) + "</tr>"


def _name_cell(entry: dict) -> str:
    name_text = entry.get("name", entry.get("id", ""))
    name = external_link(entry.get("url", ""), esc(name_text))
    kind = f'<br><span class="kind-of">{esc(entry["kind"])}</span>' if entry.get("kind") else ""
    details = f' <a class="to-details" href="#e-{esc(entry.get("id", ""))}">details</a>'
    return f'<th scope="row" data-sort="{esc(name_text.casefold())}">{name}{kind}{details}</th>'


def _layer_cell(cell: dict | None, site: Site, ctx: PageContext) -> str:
    if not cell:
        return '<td data-sort=""><span class="muted">not recorded</span></td>'
    level_sort = LEVEL_SORT.get(cell.get("level", ""), "")
    return f'<td data-sort="{level_sort}">{status_badge(cell.get("level", ""))}<br>{text_with_refs(cell, site, ctx)}</td>'


def _algorithm_links(algo_ids: list[str], when_empty: str, site: Site, ctx: PageContext) -> str:
    links = [
        f'<a href="{ctx.link(f"algorithms/{esc(algo_id)}.html")}">{esc(site.algorithms.get(algo_id, {}).get("name", algo_id))}</a>'
        for algo_id in algo_ids
    ]
    return ", ".join(links) if links else f'<span class="muted">{esc(when_empty)}</span>'


def _params(entry: dict) -> str:
    return f'<br><span class="params">{esc(entry["params"])}</span>' if entry.get("params") else ""


def _milestone_sort(milestone: dict | None) -> str:
    """A milestone date padded to its last day: 2027 -> 2027-12-31, 2027-03 -> 2027-03-31; none is empty."""
    when = str((milestone or {}).get("date") or "")
    parts = when.split("-")
    try:
        if len(parts) == 1:
            return f"{int(parts[0]):04d}-12-31"
        if len(parts) == 2:
            year, month = int(parts[0]), int(parts[1])
            return f"{year:04d}-{month:02d}-{calendar.monthrange(year, month)[1]:02d}"
    except ValueError:
        return when
    return when


def _milestone(milestone: dict | None, site: Site, ctx: PageContext) -> str:
    if not milestone:
        return '<span class="muted">none published</span>'
    when = f' <span class="when">({esc(milestone["date"])})</span>' if milestone.get("date") else ""
    return text_with_refs(milestone, site, ctx) + when


def _see_also(see_also: dict | None, site: Site, ctx: PageContext) -> str:
    """Rows of another category linked from this page, not repeated in it (pq-roadmap-site-v3#D31)."""
    if not see_also:
        return ""
    links = []
    for link in see_also.get("links", []):
        category_id, entry_id = link.get("category", ""), link.get("entry", "")
        entry = next((e for e in site.categories.get(category_id, {}).get("entries", []) if e.get("id") == entry_id), {})
        href = ctx.link(f"{category_id}.html") + f"#row-{entry_id}"
        links.append(f'<li><a href="{esc(href)}">{esc(entry.get("name", entry_id))}</a></li>')
    return f'<h2 id="see-also">On other pages</h2>\n<p>{text(see_also.get("text", ""), site, ctx)}</p>\n<ul>{"".join(links)}</ul>'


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
