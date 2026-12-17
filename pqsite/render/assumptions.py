"""`algorithms/assumptions.html`: what each classical scheme rests on, and its published levels (pq-roadmap-site-v3#D29).

One row per entry of `data/assumptions.json`; every cell is cited or says "none published (searched <date>)" (D27,
D30). The intro and the note come from the same file, cited the same way. Rendered from `algorithms.render`.
"""

from __future__ import annotations

from ..sitedata import ASSUMPTION_CELLS, Site
from .base import PageContext, esc, table_scroll, human_date, page, ref_list, text, text_with_refs

PATH = "algorithms/assumptions.html"
TITLE = "What the classical schemes rest on"
ALGORITHM_HEADING = "Algorithm"
# Each column's heading, printed in the heading row and repeated in every cell's `data-label`, which is what names the
# value once the row reads as a card below 40rem (pq-plan73#D47).
CELL_HEADINGS = {
    "rests_on": "Rests on",
    "designed": "Designed level",
    "classical": "Best published classical estimate",
    "pitfall": "Known classical pitfall",
    "quantum": "Latest quantum estimate",
    "exposes": "What a break exposes",
}


def anchor(algo_id: str) -> str:
    """The id of an algorithm's row, linked from its own page."""
    return f"a-{algo_id}"


def render(site: Site) -> str:
    ctx = PageContext(PATH)
    data = site.assumptions or {}
    sections = [
        f'<p class="kind-of"><a href="{ctx.link("algorithms/index.html")}">All algorithms</a></p>',
        "\n".join(f"<p>{text(paragraph, site, ctx)}</p>" for paragraph in data.get("intro", [])),
        _table(data.get("rows", []), site, ctx),
        '<h2 id="erosion-and-quantum">Classical erosion and the quantum break</h2>' if data.get("note") else "",
        "\n".join(f"<p>{text(paragraph, site, ctx)}</p>" for paragraph in data.get("note", [])),
        ref_list(site, ctx),
    ]
    return page(TITLE, "\n".join(section for section in sections if section), site, ctx)


def _table(rows: list[dict], site: Site, ctx: PageContext) -> str:
    if not rows:
        return '<p class="notice">The comparison is being written.</p>'
    head = f'<th scope="col">{esc(ALGORITHM_HEADING)}</th>' + "".join(f'<th scope="col">{esc(CELL_HEADINGS[key])}</th>' for key in ASSUMPTION_CELLS)
    body = "".join(_row(row, site, ctx) for row in rows if isinstance(row, dict))
    return (
        table_scroll("Assumptions compared") + '<table class="assumptions">'
        "<caption>Each cell cites its source; a cell without a published figure gives the date of the search.</caption>"
        f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>"
    )


def _row(row: dict, site: Site, ctx: PageContext) -> str:
    algo_id = row.get("algorithm", "")
    algorithm = site.algorithms.get(algo_id, {})
    name = esc(row.get("label") or algorithm.get("name") or algo_id)
    link = f'<a href="{ctx.link(f"algorithms/{esc(algo_id)}.html")}">{name}</a>' if algorithm else name
    cells = "".join(f'<td data-label="{esc(CELL_HEADINGS[key])}">{_cell(row.get(key), site, ctx)}</td>' for key in ASSUMPTION_CELLS)
    return f'<tr id="{esc(anchor(algo_id))}"><th scope="row" data-label="{esc(ALGORITHM_HEADING)}">{link}</th>{cells}</tr>'


def _cell(cell: object, site: Site, ctx: PageContext) -> str:
    if not isinstance(cell, dict):
        return '<span class="muted">not recorded</span>'
    if "none_searched" in cell:
        searched = str(cell["none_searched"])
        return f'<span class="muted">None published (searched <time datetime="{esc(searched)}">{human_date(searched)}</time>)</span>'
    return text_with_refs(cell, site, ctx)
