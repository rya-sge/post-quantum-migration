"""The dedicated chain pages, one per entry of `CHAIN_PAGES` (D381): everything the site holds about one chain,
assembled on one page, in an order a reader can follow.

**Nothing here is a fact of this module's own.** Every level, date, byte size, count, proposal statement and source
is rendered from the data the rest of the site is built from:

- the chain's row of `data/categories/chains.json` — its layer cells, its "Ready for users" checklist, its upgrade
  path, its "Old keys" answer, its details and its milestone;
- `data/algorithms.json` — the schemes the row names, with their standing as standards, their sizes and the
  published research on them;
- `data/bitcoin-exposure.json` — the exposed-keys headline, on the one chain that dataset is about;
- `data/standards.json` — the documents the row's own texts name;
- `data/diagrams.json` — the one diagram placed at this page's `intro` slot.

What the page adds is its own prose and its own order. The prose lives in `data/chain-pages/<id>.json`, one lead per
section, and the loader refuses a reference or a digit in it (D382): on this site a factual claim cites its source,
so a block that cannot cite cannot carry one, and a figure typed into a deep page is the copy that goes stale while
nobody re-reads it. A claim the page needs belongs in the row, which cites.

**One page shape for a chain that has shipped and a chain that has not.** `sitedata.chain_page_sections` decides from
the row which sections this chain's page draws, and a section whose body would be empty is absent, lead and heading
included. A chain running post-quantum signatures since its genesis therefore has no upgrade-path section rather than
an empty one, and a chain with nothing shipped has no "Ready for users" section rather than four empty criteria.

That is the whole design. A row corrected on the Blockchains page corrects this page in the same build, and there is
no second copy of any figure to fall out of step with the first.
"""

from __future__ import annotations

from ..sitedata import (
    CATEGORY_TITLES, CHAIN_PAGE_SECTIONS, CHAIN_PAGES, EXPOSURE_CHAIN, Site, chain_page_sections,
    chain_page_standards, chain_row,
)
from .algorithms import (
    PARAMETER_SET_HEADING, PUBLIC_KEY_HEADING, SECURITY_LEVEL_HEADING, SIGNATURE_HEADING, SIGNATURE_RATIO_HEADING,
    STATEFUL_HEADING, level_text, signature_ratio, stateful_text,
)
from .base import (
    PageContext, breadcrumb_to, esc, page, prose, ref_list, standard_link, status_badge, table_scroll, text,
    text_with_refs, time_tag,
)
from .bitcoin_exposure import PAGE_PATH as EXPOSURE_PAGE
from .category import NODE_UPGRADES_PAGE, layer_label, old_keys_item, upgrade_path_item
from .figures import figures_at
from .ready import ready_block

SECTION = ("networks", "Networks")  # the breadcrumb's middle crumb: a chain page sits where its category sits
CHAINS_PAGE = "chains.html"
BITCOIN_LAYERS_PAGE = "bitcoin-layers.html"
# The chain whose sidechains and rollups have a category of their own (D117), named in that chain's "elsewhere" list.
LAYERS_CHAIN = "bitcoin"
STANDARD_COLUMNS = ("Document", "Published by", "Its own title")


def render(site: Site) -> dict[str, str]:
    return {path: _chain_page(chain_id, path, site) for chain_id, path in CHAIN_PAGES.items()}


def _chain_page(chain_id: str, path: str, site: Site) -> str:
    ctx = PageContext(path)
    content = site.chain_pages.get(chain_id) or {}
    row = chain_row(site, chain_id)
    title = content.get("title") or f"{row.get('name', chain_id)}: the post-quantum work in detail"
    crumbs = breadcrumb_to(ctx, *SECTION, row.get("name", chain_id), path)
    if not row:
        body = '<p class="notice">The row this page is built from is not loaded.</p>'
        return page(title, body, site, ctx, above_title=crumbs)
    leads = content.get("sections") or {}
    parts = [
        prose(content.get("lead", ""), site, ctx, first_css="lead"),
        _row_line(row, site, ctx),
    ]
    for section_id, heading in chain_page_sections(site, chain_id):
        drawn = SECTION_BODIES[section_id](chain_id, row, site, ctx)
        if not drawn:
            continue
        lead = prose(leads[section_id], site, ctx) + "\n" if leads.get(section_id) else ""
        parts.append(f'<section id="{esc(section_id)}">\n<h2>{esc(heading)}</h2>\n{lead}{drawn}\n</section>')
    parts.append(ref_list(site, ctx))
    return page(title, "\n".join(part for part in parts if part), site, ctx, above_title=crumbs)


def _row_line(row: dict, site: Site, ctx: PageContext) -> str:
    """Where this page's facts come from, and when the row was last checked.

    The date is the row's own `as_of`, because this page has no date of its own: it holds no fact of its own."""
    href = esc(ctx.link(f"{CHAINS_PAGE}#row-{row.get('id', '')}"))
    return (
        '<p class="as-of">Everything below is rendered from this chain&rsquo;s row on the '
        f'<a href="{href}">{esc(CATEGORY_TITLES["chains"])} page</a>, as of '
        f'{time_tag(row.get("as_of", ""))}, and from the pages that row links.</p>'
    )


def _facts_table(caption: str, facts: list[tuple[str, str]]) -> str:
    """The page's one table shape for a list of label-and-answer pairs; a pair with no answer is dropped.

    It is the site's `facts` table, the shape the algorithm pages and the exposed-keys page already use: two columns,
    no heading row, and each row's own header naming its value. That is why its cells carry no `data-label` — the
    row reads "<name>: <value>" as a card on a phone without one (log D149, `tests/test_table_cards_73.py`)."""
    rows = "".join(
        f'<tr><th scope="row">{esc(label)}</th><td>{value}</td></tr>' for label, value in facts if value
    )
    if not rows:
        return ""
    return (
        table_scroll(caption)
        + f'<table class="facts"><caption>{esc(caption)}</caption>'
        f"<tbody>{rows}</tbody></table></div>"
    )


# --- the sections ----------------------------------------------------------------------------


def _standing(chain_id: str, row: dict, site: Site, ctx: PageContext) -> str:
    """The row's graded cells in full, then the facts beside them: what it signs with and what comes next.

    The table on the Blockchains page shows the short line of a long cell and keeps the full text for the row's
    details; here each cell is whole, under its own heading, with its badge above it.

    One item per graded layer, as the row's own details list is: the cell's text is the record the row keeps, not
    the page's prose, and it is rendered here in the same markup it has there rather than recast as a paragraph."""
    layers = (site.categories.get("chains") or {}).get("layers", [])
    cells = row.get("layers") or {}
    written = []
    for layer in [name for name in layers if name in cells] + [name for name in cells if name not in layers]:
        cell = cells.get(layer) or {}
        written.append(
            f'<li class="chain-layer" id="layer-{esc(layer)}"><h3>{esc(layer_label(layer))}</h3>'
            f'<p>{status_badge(cell.get("level", ""))}</p>'
            f"{text_with_refs(cell, site, ctx)}</li>"
        )
    written = [f'<ul class="chain-standing">{"".join(written)}</ul>'] if written else []
    milestone = row.get("milestone") or {}
    when = f' <span class="when">({time_tag(milestone["date"])})</span>' if milestone.get("date") else ""
    facts = [
        ("Parameters", text(row["params"], site, ctx) if row.get("params") else ""),
        ("Next milestone", text_with_refs(milestone, site, ctx) + when if milestone.get("text") else ""),
    ]
    return "".join(written) + _facts_table("Other facts the row records", facts)


def _ready(chain_id: str, row: dict, site: Site, ctx: PageContext) -> str:
    """The row's "Ready for users" checklist (pq-readability-nav#D17), rendered by the helper the category page uses,
    so one checklist is never described in two ways."""
    item = ready_block(row, site, ctx)
    return f'<ul class="chain-ready">{item}</ul>' if item else ""


def _design(chain_id: str, row: dict, site: Site, ctx: PageContext) -> str:
    return figures_at(ctx.path, "intro", site, ctx)


def _published(chain_id: str, row: dict, site: Site, ctx: PageContext) -> str:
    """The row's own details, in the order the row records them, each with its sources. This is the same list the
    row's details section on the Blockchains page carries, rendered from the same field."""
    items = "".join(f"<li>{text_with_refs(detail, site, ctx)}</li>" for detail in row.get("details", []))
    return f'<ul class="chain-details">{items}</ul>' if items else ""


def _schemes(chain_id: str, row: dict, site: Site, ctx: PageContext) -> str:
    """Each scheme the row names, from `algorithms.json`: what standardises it, how big its signatures are and what
    has been published about its security.

    The post-quantum schemes first, then what the chain signs with today. A row that grades a layer at the top of the
    scale on a scheme nobody has standardised says so here, in the scheme's own `standard` and `status` fields, which
    is why those two lines come before everything else about it.

    **The published research is listed for the post-quantum schemes only.** For a scheme nobody has standardised,
    what is known about its security is the question the reader came with, and there is no standards body's review to
    stand in for it. For the classical schemes the research answers a question this whole site already presumes the
    answer to, and the two estimate papers would be the longest thing on the page; the scheme's own page carries them.
    """
    post_quantum = list(row.get("schemes") or [])
    written = []
    for algo_id in post_quantum + [algo_id for algo_id in row.get("today") or [] if algo_id not in post_quantum]:
        algorithm = site.algorithms.get(algo_id)
        if algorithm is None:
            continue
        href = esc(ctx.link(f"algorithms/{algo_id}.html"))
        standing = [
            f'<p class="kind-of">{text(algorithm["standard"], site, ctx)}</p>' if algorithm.get("standard") else "",
            f'<p class="kind-of">{esc(algorithm["status"])}</p>' if algorithm.get("status") else "",
        ]
        written.append(
            f'<h3><a href="{href}">{esc(algorithm.get("name", algo_id))}</a></h3>'
            + "".join(part for part in standing if part)
            + (prose(algorithm["summary"], site, ctx, refs=algorithm.get("refs", []))
               if algorithm.get("summary") else "")
            + _signature_sizes(algorithm, site, ctx)
            + (_security_research(algorithm, site, ctx) if algo_id in post_quantum else
               '<p>What has been published about this scheme&rsquo;s security is on '
               f'<a href="{href}">its own page</a>.</p>')
        )
    return "\n".join(written)


def _signature_sizes(algorithm: dict, site: Site, ctx: PageContext) -> str:
    """The scheme's own `signature_sizes` rows, with the same columns and the same helpers as the algorithm pages."""
    sizes = [size for size in algorithm.get("signature_sizes") or [] if isinstance(size, dict)]
    if not sizes:
        return ""
    columns = (PARAMETER_SET_HEADING, SECURITY_LEVEL_HEADING, PUBLIC_KEY_HEADING, SIGNATURE_HEADING,
               SIGNATURE_RATIO_HEADING, STATEFUL_HEADING)
    head = "".join(f'<th scope="col">{esc(heading)}</th>' for heading in columns)
    body = "".join(
        f'<tr><th scope="row" data-label="{esc(PARAMETER_SET_HEADING)}">{_set_cell(size, site, ctx)}</th>'
        f'<td data-label="{esc(SECURITY_LEVEL_HEADING)}">{level_text(size)}</td>'
        f'<td class="num" data-label="{esc(PUBLIC_KEY_HEADING)}">{_bytes(size.get("public_key"))}</td>'
        f'<td class="num" data-label="{esc(SIGNATURE_HEADING)}">{_bytes(size.get("signature"))}</td>'
        f'<td class="num" data-label="{esc(SIGNATURE_RATIO_HEADING)}">{signature_ratio(size.get("signature"))}</td>'
        f'<td data-label="{esc(STATEFUL_HEADING)}">{stateful_text(size)}</td></tr>'
        for size in sizes
    )
    caption = f"Signature sizes of {algorithm.get('name', '')}"
    return (
        table_scroll(caption)
        + f'<table class="sizes-compared"><caption>{esc(caption)}</caption>'
        f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>"
    )


def _set_cell(size: dict, site: Site, ctx: PageContext) -> str:
    """A size row's parameter set, with its note under it where it has one, as the algorithm pages write it."""
    refs = size.get("refs", [])
    if not size.get("note"):
        return esc(size.get("set", "")) + text_with_refs({"text": "", "refs": refs}, site, ctx)
    note = text_with_refs({"text": size["note"], "refs": refs}, site, ctx)
    return f'{esc(size.get("set", ""))}<br><span class="size-note">{note}</span>'


def _bytes(value: object) -> str:
    return f"{value:,}" if isinstance(value, int) and not isinstance(value, bool) else ""


def _security_research(algorithm: dict, site: Site, ctx: PageContext) -> str:
    """What has been published about the scheme's security, newest first, from the entries the algorithm page lists;
    a scheme with none says on which day that was searched, so silence is never mistaken for a clean bill."""
    heading = "<h4>Published research on its security</h4>"
    entries = sorted(algorithm.get("security") or [], key=lambda item: str(item.get("date", "")), reverse=True)
    if not entries:
        searched = algorithm.get("security_searched")
        return (f"{heading}\n<p>No published security result found (searched {time_tag(searched)}).</p>"
                if searched else "")
    items = "".join(
        f'<li>{time_tag(str(item.get("date", "")))} '
        f'{text_with_refs({"text": item.get("finding", ""), "refs": item.get("refs", [])}, site, ctx)}</li>'
        for item in entries
    )
    return f'{heading}\n<ul class="security-research">{items}</ul>'


def _path(chain_id: str, row: dict, site: Site, ctx: PageContext) -> str:
    """The published upgrade path, rendered by the helper the category page uses, so the two pages cannot describe
    one path in two ways. It carries the "keys that never move" line the path's own `old_keys` field holds."""
    item = upgrade_path_item(row, site, ctx)
    return f'<ul class="chain-path">{item}</ul>' if item else ""


def _oldkeys(chain_id: str, row: dict, site: Site, ctx: PageContext) -> str:
    """The row's "Old keys" answer: its unranked label and the project's own words (D280)."""
    item = old_keys_item(row, site, ctx)
    return f'<ul class="chain-old-keys">{item}</ul>' if item else ""


def _exposure(chain_id: str, row: dict, site: Site, ctx: PageContext) -> str:
    """The headline of the exposed-keys page, from its own dataset (D258), with the link to the page itself.

    The counts and totals only, never the address rows: the page that publishes those publishes them above the rules
    a reader needs in order to read them, and half of that page would be the worst of both.
    """
    data = site.bitcoin_exposure
    top = data.get("top100") or {}
    facts = [
        ("Addresses read from the chain", f"{top.get('checked', 0)}"),
        ("Of those, exposed", f"{top.get('exposed_addresses', 0)}"),
        ("Bitcoin at exposed addresses", f"{_btc(top.get('exposed_btc'))} BTC" if top.get("exposed_btc") else ""),
        ("Share of all bitcoin issued", _share(top.get("exposed_btc"), data.get("supply_btc"))),
        ("Read from the chain on", time_tag(data.get("as_of", ""))),
    ]
    link = esc(ctx.link(EXPOSURE_PAGE))
    return _facts_table("The exposed-keys headline", facts) + (
        "\n<p>The rules that decide when a key becomes readable, the addresses themselves and how these figures "
        f'compare with other published counts are on the <a href="{link}">exposed-keys page</a>.</p>'
    )


def _btc(value: object) -> str:
    return f"{value:,.0f}" if isinstance(value, (int, float)) and not isinstance(value, bool) else ""


def _share(amount: object, supply: object) -> str:
    if not isinstance(amount, (int, float)) or not isinstance(supply, (int, float)) or not supply:
        return ""
    return f"{100 * amount / supply:.1f}%"


def _standards(chain_id: str, row: dict, site: Site, ctx: PageContext) -> str:
    """Every document the row's own texts name, with its publisher and its own title.

    The list is derived from the row's `[[std:…]]` markers, so it names no document the row does not cite and loses
    one by itself when the row stops naming it.
    """
    named = chain_page_standards(site, row)
    if not named:
        return ""
    head = "".join(f'<th scope="col">{esc(heading)}</th>' for heading in STANDARD_COLUMNS)
    body = ""
    for std_id in named:
        standard = site.standards[std_id]
        body += (
            f'<tr><th scope="row" data-label="{esc(STANDARD_COLUMNS[0])}">{standard_link(std_id, site)}</th>'
            f'<td data-label="{esc(STANDARD_COLUMNS[1])}">{esc(standard.get("body", ""))}</td>'
            f'<td data-label="{esc(STANDARD_COLUMNS[2])}">{esc(standard.get("title", ""))}</td></tr>'
        )
    caption = "The documents this page names"
    return (
        table_scroll(caption)
        + f'<table class="chain-standards"><caption>{esc(caption)}</caption><thead><tr>{head}</tr></thead>'
        f"<tbody>{body}</tbody></table></div>"
    )


def _elsewhere(chain_id: str, row: dict, site: Site, ctx: PageContext) -> str:
    """Where else on the site this chain appears, each link carrying the count the page itself would show."""
    links = [
        f'<li><a href="{esc(ctx.link(f"{CHAINS_PAGE}#row-{chain_id}"))}">'
        f'{esc(CATEGORY_TITLES["chains"])}: the row this page is built from</a></li>'
    ]
    upgrades = site.node_upgrade_counts().get(chain_id, 0)
    if upgrades:
        href = esc(ctx.link(f"{NODE_UPGRADES_PAGE}#chain-{chain_id}"))
        links.append(f'<li><a href="{href}">Node upgrades: {upgrades} cited '
                     f'release{"s" if upgrades != 1 else ""}</a></li>')
    if chain_id == EXPOSURE_CHAIN and site.bitcoin_exposure:
        links.append(f'<li><a href="{esc(ctx.link(EXPOSURE_PAGE))}">Exposed public keys, address by address</a></li>')
    if chain_id == LAYERS_CHAIN and site.categories.get("bitcoin-layers"):
        count = len(site.categories["bitcoin-layers"].get("entries", []))
        href = esc(ctx.link(BITCOIN_LAYERS_PAGE))
        links.append(f'<li><a href="{href}">{esc(CATEGORY_TITLES["bitcoin-layers"])}: {count} sidechains and '
                     "rollups</a></li>")
    for item in row.get("see_also", []):
        category_id, entry_id = item.get("category", ""), item.get("id", "")
        category = site.categories.get(category_id) or {}
        entry = next((other for other in category.get("entries", []) if other.get("id") == entry_id), {})
        if not entry:
            continue
        href = esc(ctx.link(f"{category_id}.html#row-{entry_id}"))
        links.append(f'<li><a href="{href}">{esc(entry.get("name", entry_id))}, on the '
                     f'{esc(CATEGORY_TITLES.get(category_id, category_id))} page</a></li>')
    return f'<ul class="chain-elsewhere">{"".join(links)}</ul>'


# Which function draws each section of `CHAIN_PAGE_SECTIONS`. A section whose function returns nothing renders
# nothing at all, its heading and its lead included, so no heading ever stands over an empty space.
SECTION_BODIES = {
    "standing": _standing,
    "ready": _ready,
    "design": _design,
    "published": _published,
    "schemes": _schemes,
    "path": _path,
    "oldkeys": _oldkeys,
    "exposure": _exposure,
    "standards": _standards,
    "elsewhere": _elsewhere,
}
assert set(SECTION_BODIES) == {section_id for section_id, _ in CHAIN_PAGE_SECTIONS}, \
    "a section of CHAIN_PAGE_SECTIONS has no body function, or the other way round"
