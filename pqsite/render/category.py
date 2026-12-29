"""The category pages, one renderer generic over each category's `layers` (plan §3.6, §3.7)."""

from __future__ import annotations

import calendar
import unicodedata

from ..sitedata import (
    ACCOUNTS_VIA, TABLE_FILTERS, CATEGORY_TITLES, CHAIN_PAGES, EXTRA_COLUMNS, KEY_TECH_LABELS, LEGEND, PATH_OTHER_LAYER,
    TESTING_WHERE, USE_PURPOSES, USE_SCHEME_NOT_NAMED, VENDOR_LINK_CATEGORIES, MarketRank, Site, diagram_placements,
)
from . import charts
from .base import (
    PageContext, breadcrumb, esc, section_siblings, table_scroll, external_link, item_html, legend_line, page, plain_text, prose, ref_list, ref_marker, status_badge, text, text_with_refs,
    time_tag,
)
from .figures import figures_at
from .ready import ready_badge, ready_block

LAYER_LABELS = {
    "accounts": "Accounts",
    "consensus": "Consensus",
    "status": "Status",
    "integrity": "Device integrity",
    "channel": "Channel",
    "coin-keys": "Coin keys (PQ signing)",
    "chain-support": "Chain support",
    "keys": "Keys (signing & encryption)",  # D113
    "certificates": "Certificates (PKI)",
    "transport": "TLS transport",
    "validator-keys": "Validator keys",  # staking providers
    "registration": "PQ registration",
    "protocol": "Protocol keys & contracts",  # staking (N7)
    "staked": "Staked validators & coins",
    "user-funds": "User funds",  # D117
    "peg": "Peg",
    # The four legs of a CDN or cloud edge, in the order a request travels them.
    "visitor-edge": "Visitor \u2192 edge",
    "inside-network": "Inside the network",
    "edge-origin": "Edge \u2192 origin",
    "pq-auth": "PQ authentication",
}

# The two company columns of `EXTRA_COLUMNS`, where each sits in the row, and its heading.
# `country` comes right after the name, as part of saying who the row is; `customer-action` comes after the last
# layer, because it reads as the answer to "and what do I have to do about those columns?".
EXTRA_COLUMN_HEADINGS = {"country": "Country (headquarters)", "customer-action": "Customer action"}
assert set(EXTRA_COLUMN_HEADINGS) == set(EXTRA_COLUMNS)

# The `today` column holds whatever a row's `today` lists, and that is not always a signature scheme:
# on rollup-proofs the values are curves (bn254, bls12-381) beside schemes (ecdsa-secp256k1), so
# "Signatures today" is wrong for half of them. A category may name the column; the rest keep the
# default. D292, 2026-12-22.
TODAY_HEADING_DEFAULT = "Signatures today"
TODAY_HEADINGS = {"rollup-proofs": "Classical today"}
assert set(TODAY_HEADINGS) <= set(CATEGORY_TITLES), "a today heading names a category that does not exist"


def _today_heading(category_id: str) -> str:
    return TODAY_HEADINGS.get(category_id, TODAY_HEADING_DEFAULT)

COLUMNS_AFTER_NAME = ("country",)
COLUMNS_AFTER_LAYERS = ("customer-action",)
assert sorted(COLUMNS_AFTER_NAME + COLUMNS_AFTER_LAYERS) == sorted(EXTRA_COLUMNS)

# The key technology is shown at the start of this layer's cell (#D41; pq-provider-split-paths#D6).
KEY_TECH_LAYER = "keys"
# Layers shown in the table and the summary line but never counted in a row's summary (pq-provider-split-paths#D4):
# a TLS key exchange protects connections, not keys, so it does not make a provider look further along.
SECONDARY_LAYERS: frozenset[str] = frozenset({"transport"})
NOT_COUNTED_NOTE = " (not counted in the row's summary)"
VENDOR_LINK_LABELS = {"hsm_vendors": "HSM named", "mpc_vendors": "MPC vendor named", "enclaves": "enclave named"}

# Sort values (pq-roadmap-site-v2 §3.2): a layer level by its rank in the legend, in production 1 ... n/a 8.
LEVEL_SORT = {level: position for position, level in enumerate(LEGEND, start=1)}
STAGE_HEADING = "Rollup stage (ETHBEAT)"  # only on a category with a `stage_note`
RANK_CHAINS = "chains"  # the one category ranked by market cap (#D5)
CMC_ATTRIBUTION_URL = "https://coinmarketcap.com/"
X_PROFILE = "https://x.com/"  # a row's `channels.x` handle links here (N5)
NODE_UPGRADES_PAGE = "node-upgrades.html"  # linked above the chains table and from each chains row (pq-plan73#D48)
READY_BADGE_LAYER = "accounts"  # the cell that carries a row's "Ready for users: n of m" (pq-readability-nav#D17)

# "Usable today" (pq-improvement-report#D6, #D41): whether a holder can use post-quantum keys on mainnet today, derived
# from the Accounts cell and never stored. The words a reader sees for each answer.
USABLE_TODAY_LABELS = {"yes": "Yes", "smart-account": "Via a smart account", "not-yet": "Not yet", "na": "n/a"}
USABLE_TODAY_LEVELS = frozenset({"production", "live", "partly-live"})  # on mainnet, for anyone (D6)
USABLE_TODAY_CATEGORY = RANK_CHAINS  # Blockchains only (pq-improvement-report#D18)
USABLE_TODAY_HEADING = "Usable today"
CHECKED_WORD = "Checked"  # the line under every row's name, its `as_of` (pq-improvement-report#D10, #D31)


def usable_today(accounts_cell: dict) -> str:
    """The one place the Usable today rule lives (pq-improvement-report#D6, #D41): "yes" for In production, Live or
    Partly live with no `via`; "smart-account" for those levels with `via: contracts`; "not-yet" for Testing and below
    (testnets included) and for `via: backup`; "na" for an n/a cell. The row's line, its search words and the export
    all call this, never re-derive it."""
    level = accounts_cell.get("level")
    if level == "na":
        return "na"
    if level not in USABLE_TODAY_LEVELS:
        return "not-yet"
    via = accounts_cell.get("via")
    if via is None:
        return "yes"
    return "smart-account" if via == "contracts" else "not-yet"


def _usable_today_words(entry: dict) -> str:
    """The row's answer as the reader sees it, or "" where the row has no Accounts cell to answer from."""
    accounts = (entry.get("layers") or {}).get("accounts")
    return USABLE_TODAY_LABELS[usable_today(accounts)] if accounts else ""


def render(site: Site) -> dict[str, str]:
    return {f"{category_id}.html": _category_page(category_id, site) for category_id in CATEGORY_TITLES}


def _category_page(category_id: str, site: Site) -> str:
    ctx = PageContext(f"{category_id}.html")
    category = site.categories.get(category_id)
    title = (category or {}).get("title") or CATEGORY_TITLES[category_id]
    where_am_i = breadcrumb(ctx, category_id) + section_siblings(ctx, category_id)  # pq-readability-nav#D7
    if category is None:
        body = '<p class="notice">The data for this category is coming.</p>'
        return page(title, body, site, ctx, above_title=where_am_i)
    # The rows come first (log D397). The legend, the counts and the charts explain the table, so they follow it
    # under a heading of their own, where a reader who has read a row goes to find out how to read it.
    sections = [
        _intro(category.get("intro", ""), site, ctx),
        figures_at(ctx.path, "intro", site, ctx),
        f'<p class="as-of">Data as of {time_tag(category.get("as_of", ""))}.</p>',
        _node_upgrades_note(category_id, site, ctx),
        _status_table(category_id, category, site, ctx),
        top_chains_figure(category, category.get("entries", []), site, ctx),
        READING_THIS_TABLE_HEADING,
        legend_line(ctx, provider=bool(category.get("provider"))),
        _legend_note(category, site, ctx),
        _level_summary(category, ctx),
        overview(category, category.get("entries", []), site, ctx),
        _stage_note(category, site, ctx),
        _rank_attribution(category_id, site, ctx),
        _see_also(category.get("see_also"), site, ctx),
        _uses_legend(category),
        '<div class="row-details">',
        _details(category_id, category, site, ctx),
        "</div>",
        _item_list("Gaps", "gaps", category.get("gaps", []), site, ctx),
        _item_list("What holders and integrators should check", "takeaways", category.get("takeaways", []), site, ctx),
        ref_list(site, ctx),
    ]
    return page(title, "\n".join(section for section in sections if section), site, ctx, above_title=where_am_i)


def _intro(intro: str | list, site: Site, ctx: PageContext) -> str:
    """One paragraph, or a lead paragraph and a list of the rest (pq-roadmap-site-v2 §3.2, D14); a list that holds a
    nested list is a prose field instead: paragraphs and bulleted lists, the first paragraph as the lead (#D60)."""
    if isinstance(intro, str):
        return f"<p>{text(intro, site, ctx)}</p>"
    if any(isinstance(item, list) for item in intro):  # paragraphs and bulleted lists (#D60)
        return prose(intro, site, ctx, first_css="lead")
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


def _layer_label(layer: str) -> str:
    return LAYER_LABELS.get(layer, layer.replace("-", " ").capitalize())


# The names the dedicated chain pages render a row's blocks by (D381). They are this module's own functions under
# public names, not copies: a page that described one upgrade path, one "Old keys" answer or one layer label
# differently from the table it came from would be the drift those pages exist to avoid.
layer_label = _layer_label


def _sortable_heading(label: str) -> str:
    return f'<th scope="col" data-sortable>{label}</th>'


def _in_panel(heading: str) -> str:
    """A column heading the list view folds into the panel: the class rides on the `<th>` it was given."""
    return heading.replace('<th scope="col"', '<th scope="col" class="in-panel"', 1) \
        if 'class=' not in heading.split(">")[0] else heading


def _level_summary(category: dict, ctx: PageContext) -> str:
    """One line per layer: how many rows sit at each level present, each with its shape and word
    (pq-readability-hw-staking#D5, #D43), counted from the same rows as the table."""
    entries = category.get("entries", [])
    lines = []
    for layer in category.get("layers", []):
        counts = _layer_level_counts(entries, layer)
        # A layer no row has a cell for yet still gets its line, as its column is in the table (pq-provider-split-paths#D3).
        badges = " · ".join(_counted_badge(level, count) for level, count in counts) or '<span class="muted">not recorded</span>'
        label = _layer_label(layer) + (NOT_COUNTED_NOTE if layer in SECONDARY_LAYERS else "")
        lines.append(f"<li><strong>{esc(label)}:</strong> {badges}</li>")
    if not lines:
        return ""
    return (f'<div class="level-summary"><p class="level-summary-title">Rows per level '
            f'(<a href="{ctx.link("about.html#summary-line")}">about this line</a>):</p><ul>{"".join(lines)}</ul></div>')


def _layer_level_counts(entries: list[dict], layer: str) -> list[tuple[str, int]]:
    """How many rows sit at each level of one layer, in legend order, levels with no row left out: the table's count,
    shared by the summary line and the overview."""
    levels = [((entry.get("layers") or {}).get(layer) or {}).get("level") for entry in entries]
    return [(level, levels.count(level)) for level in LEGEND if level in levels]


OVERVIEW_NOT_COUNTED = "not counted in the level"  # a SECONDARY_LAYERS bar's note (log D163, pq-readability-nav M4)
# An `optional_layers` bar's note (D334): its cell is written only where a project has published something, so most
# rows carry no level and the bar counts the ones that do. A "not recorded" segment of 86 would say nothing a reader
# could use, and the page's legend keys the nine levels alone, which `checks.py` holds a chart to.
OVERVIEW_ONLY_RECORDED = "only the rows with a cell"
TOP_CHAINS_SHOWN = 10
TOP_CHAINS_SUMMARY = "The ten best-ranked chains by market cap"


OVERVIEW_PER_LAYER = "a row appears once per layer"  # so nobody adds the bars together (log D241)


def overview(category: dict, rows: list[dict], site: Site, ctx: PageContext) -> str:
    """The category at a glance (pq-readability-nav#D11, #D12, #D13): a bar per layer of its rows per level, as the
    table counts them. It follows the table under "Reading this table" (log D397); the ranked chains page's ten
    best-ranked chains are a fold of their own right after the table, in `top_chains_figure`. The summary line stays its text equivalent (log D148).

    The figure names the table its segments filter, so `site.js` can wire the two together (log D241)."""
    optional = frozenset(category.get("optional_layers") or ())
    bars = [_layer_bar(rows, layer, optional=layer in optional) for layer in category.get("layers", [])]
    caption = f"Rows per level in each layer of {category.get('title', '')} — {OVERVIEW_PER_LAYER}"
    chart = charts.stacked_chart(caption, bars, "rows")
    if not chart:
        return ""
    table = f'table-{esc(category.get("id", ""))}'
    return f'<figure class="overview" data-filter-table="{table}">{chart}</figure>'


def top_chains_figure(category: dict, rows: list[dict], site: Site, ctx: PageContext) -> str:
    """The ten best-ranked chains, each a link to its row, only where there is a rank file. Right below the table, in
    a closed fold (pq-improvement-report#D13).

    It stood inside the overview figure, D397 carried that below the rows, and the maintainer then ruled the list
    back above the table as navigation (log D397, scope note 2026-12-25). The improvement plan moved it below again:
    above the table it pushed the first chain row a screen down on a phone, and the Top 10 button already shows the
    same rows in the table. Closed, it costs one line under the rows."""
    figure = _top_chains(rows, _market_rank(category.get("id", ""), site))
    if not figure:
        return ""
    return (f'<details class="top-chains-fold"><summary>{TOP_CHAINS_SUMMARY}</summary>'
            f'{figure}</details>')


def _layer_bar(rows: list[dict], layer: str, optional: bool = False) -> charts.Bar:
    """One layer's bar: a segment per level present, then the rows with no cell for this layer. Each level's segment
    names its filter group, so the script can make the segment's number a control over the table (log D241); the
    "not recorded" segment names none, because those rows carry no level to filter on.

    An optional layer has no such segment (D334). Its cell is written only where a project has published something,
    so the rows without one are the ordinary case rather than a gap, and the bar counts the rows that carry a level
    and says so in its note."""
    counts = _layer_level_counts(rows, layer)
    not_recorded = len(rows) - sum(count for _, count in counts)
    segments = [charts.Segment(level, count, LEGEND[level].word, group=level_group(layer, level))
                for level, count in counts]
    if not_recorded and not optional:
        segments.append(charts.Segment("not-recorded", not_recorded, "not recorded"))
    notes = [OVERVIEW_NOT_COUNTED] if layer in SECONDARY_LAYERS else []
    if optional:
        notes.append(OVERVIEW_ONLY_RECORDED)
    return charts.Bar(label=_layer_label(layer), segments=segments, note="; ".join(notes) or None)


def _top_chains(rows: list[dict], market_rank: MarketRank | None) -> str:
    """The ten best-ranked chain rows, each with its rank and its accounts and consensus levels (#D11); left out with
    no rank file (§6). The caption says how the "Top 10" button differs, its N counted with the button's own test."""
    if market_rank is None:
        return ""
    ranked = sorted(
        ((market_rank.by_entry[row.get("id", "")], row) for row in rows if row.get("id", "") in market_rank.by_entry),
        key=lambda pair: pair[0],
    )
    if not ranked:
        return ""
    in_top10 = sum(_in_market_top10(rank) for rank, _ in ranked)
    items = "".join(
        f'<li><span class="top-chains-rank">#{rank}</span> <a href="#row-{esc(row.get("id", ""))}">'
        f'{esc(row.get("name", row.get("id", "")))}</a>: {_top_chain_levels(row)}</li>'
        for rank, row in ranked[:TOP_CHAINS_SHOWN]
    )
    caption = (
        f'The ten best-ranked chains by market cap ({esc(market_rank.source)}, {time_tag(market_rank.as_of)}); '
        f'{external_link(CMC_ATTRIBUTION_URL, "Data provided by CoinMarketCap.com")}. '
        f'The Top 10 button shows rank 10 or better ({in_top10} chains today); this list shows the ten best-ranked chains. '
        f'Market rank says nothing about post-quantum readiness.'
    )
    return f'<figure class="top-chains-figure"><figcaption>{caption}</figcaption><ol class="top-chains">{items}</ol></figure>'


def _top_chain_levels(row: dict) -> str:
    cells = row.get("layers") or {}
    shown = []
    for layer in ("accounts", "consensus"):
        level = (cells.get(layer) or {}).get("level")
        badge = status_badge(level) if level else '<span class="muted">not recorded</span>'
        shown.append(f"{esc(_layer_label(layer))} {badge}")
    return ", ".join(shown)


def _counted_badge(level: str, count: int) -> str:
    """A level's badge with its count: "■ 3 In production"."""
    entry = LEGEND[level]
    return (f'<span class="status status-{esc(level)}" title="{esc(entry.meaning)}">'
            f'<span class="shape" aria-hidden="true">{entry.shape}</span> {count} {esc(entry.word)}</span>')


def _status_table(category_id: str, category: dict, site: Site, ctx: PageContext) -> str:
    layers = category.get("layers", [])
    market_rank = _market_rank(category_id, site)
    entries = _ordered_entries(category.get("entries", []), market_rank)
    show_today = any(entry.get("today") for entry in entries)
    show_stage = "stage_note" in category
    head = ""
    if market_rank:
        head += _sortable_heading(RANK_HEADING)
    head += _sortable_heading("Name")
    shown_columns = category.get("extra_columns", [])
    head += _extra_headings(COLUMNS_AFTER_NAME, shown_columns)
    head += "".join(_sortable_heading(esc(_layer_label(layer))) for layer in layers)
    head += _extra_headings(COLUMNS_AFTER_LAYERS, shown_columns)
    today_heading = _today_heading(category_id)
    # `in-panel` marks a column the list view folds into the chosen row's panel (log D398); the full table shows them
    # all. The cells themselves are found by their `data-label`, which they already carry for the phone's cards.
    head += _in_panel('<th scope="col">PQ schemes</th>')
    head += _in_panel(f'<th scope="col">{esc(today_heading)}</th>') if show_today else ""
    head += _in_panel(_sortable_heading("Next milestone"))
    if show_stage:
        head += _in_panel(_sortable_heading(STAGE_HEADING))
    list_first = len(entries) >= LIST_FIRST_ROWS
    groups = {entry.get("id", ""): _filter_groups(entry, category.get("filters", []), market_rank, site, layers)
              for entry in entries}
    # Only a chains row links its node and client releases (pq-plan73#D48), and that line can be the only thing in a
    # row's details, so the details link has to know about it too (#D286).
    upgrade_counts = site.node_upgrade_counts() if category_id == RANK_CHAINS else {}
    # The chains whose row leads to a page of its own (D381), which is one more thing a row's details can hold.
    with_a_page = set(CHAIN_PAGES) if category_id == RANK_CHAINS else set()
    rows = "\n".join(
        _status_row(entry, layers, show_today, market_rank, site, ctx, show_stage, groups[entry.get("id", "")],
                    shown_columns, upgrade_counts, today_heading, entry.get("id", "") in with_a_page,
                    show_usable_today=category_id == USABLE_TODAY_CATEGORY)
        for entry in entries
    )
    caption = f"Post-quantum status of {esc(category.get('title', ''))}"
    return (
        _rank_source(market_rank)
        + _filter_bar(category_id, category.get("filters", []), groups, len(entries), layers, category)
        + _row_filter_box(category_id, ctx)
        + _sort_by(category_id, ranked=market_rank is not None)
        + _view_switch(category_id, head.count('class="in-panel"'), list_first)
        + f'<div class="rows-and-panel{"" if list_first else " full-table"}" id="rows-{esc(category_id)}">'
        + table_scroll(f"Post-quantum status of {category.get('title', '')}") + f'<table class="status-table" id="table-{esc(category_id)}">\n<caption>{caption}</caption>\n'
        f"<thead><tr>{head}</tr></thead>\n<tbody>\n{rows}\n</tbody>\n</table></div>"
        + _row_panel()
        + "</div>"
    )


READING_THIS_TABLE_HEADING = '<h2 id="reading-this-table">Reading this table</h2>'
PANEL_HEADING_ID = "picked-row"


LIST_FIRST_ROWS = 40
"""From this many rows a category page opens as the list, below it as the whole table (log D398, which the maintainer accepted with this threshold as its scope).

On 25 December 2026 Blockchains had 101 rows and the next page 23, so every threshold between 24 and 101 gives the same split and
40 is the one with nothing near it. Rendered height says the same: Blockchains is 276,086 px of full table on a
phone and the next page is 43,917. Rows rather than height because the renderer has the count and cannot know the
height, and because height moves with every prose edit and no test would notice the default flipping."""


def _view_switch(category_id: str, folded: int, list_first: bool) -> str:
    """The two ways the rows show (log D398). Drawn in the markup and revealed by the stylesheet only on a page
    `theme.js` has marked, the pattern of log D212: with no script there is one view, the whole table, and no button
    that would do nothing.

    The second button says how many columns it brings back, counted from this page's own `in-panel` headings, so a
    reader is told what the list is holding rather than left to find out (log D413). Across the category pages the
    number runs from two to four: a generic word would be wrong on nearly every one of them."""
    more = f"{folded} more column{'' if folded == 1 else 's'}"
    return (
        f'<div class="view-switch" role="group" aria-label="How the rows show" data-rows="rows-{esc(category_id)}">'
        f'<button type="button" data-view="list" aria-pressed="{"true" if list_first else "false"}">'
        'List and details</button>'
        f'<button type="button" data-view="table" aria-pressed="{"false" if list_first else "true"}">'
        f'Full table: {esc(more)}</button></div>\n'
    )


def _row_panel() -> str:
    """The box the chosen row's details move into. It carries its own heading, at the level the page's own headings
    are at: the details of a row are an `<h3>`, and without an `<h2>` in front of it the panel would open the page's
    first heading two levels below the title (axe `heading-order`, found at 1280 px on 21 pages)."""
    return (
        f'<div class="row-panel" role="region" aria-labelledby="{PANEL_HEADING_ID}" hidden>'
        f'<h2 class="panel-heading visually-hidden" id="{PANEL_HEADING_ID}">The row you picked</h2></div>'
    )


RANK_HEADING = "Rank"  # pq-readability-hw-staking#D8: the source and date sit in a line above the table


def _rank_source(market_rank: MarketRank | None) -> str:
    if market_rank is None:
        return ""
    return f'<p class="rank-source">Rank: by market cap, {esc(market_rank.source)}, {time_tag(market_rank.as_of)}.</p>\n'


def _row_filter_box(category_id: str, ctx: PageContext) -> str:
    """A "Filter rows" box (site.js; hidden without the script, like the filter bar): it matches the text a row shows,
    and the Search page indexes the full texts (pq-readability-hw-staking#D12, #D43).

    The hint says that a match can sit in a column the list is holding (log D414), in one sentence since log D463. It
    matches `data-filter-text`, which is built from the whole row, so typing "ed25519" on Blockchains returns 26 rows
    whose matching words are in the panel: without the clause the result reads as wrong."""
    box_id = f"row-filter-{esc(category_id)}"
    return (
        f'<div class="row-filter" data-row-filter-table="table-{esc(category_id)}" hidden>'
        f'<label for="{box_id}">Filter rows</label>'
        f'<input type="search" id="{box_id}" autocomplete="off" aria-describedby="{box_id}-hint" aria-controls="table-{esc(category_id)}">'
        f'<p class="row-filter-hint" id="{box_id}-hint">Shows rows holding every word typed, details included; '
        f'full texts are on the <a href="{ctx.link("search.html")}">Search page</a>.</p>'
        f'<p class="row-filter-count" aria-live="polite"></p></div>\n'
    )


SORT_BY_CHOICES = {"rank": "Rank", "name": "Name", "checked": "Last checked, newest first"}


def _sort_by(category_id: str, ranked: bool) -> str:
    """A "Sort by" control above the table (pq-improvement-report#D10, #D31), wired by site.js beside the filters and
    hidden without the script, when the rows keep the order the build wrote: by rank where the page is ranked, by name
    elsewhere. "Rank" is offered only where there is a rank; the first choice is that built order."""
    choices = [key for key in SORT_BY_CHOICES if ranked or key != "rank"]
    select_id = f"sort-by-{esc(category_id)}"
    options = "".join(f'<option value="{key}">{esc(SORT_BY_CHOICES[key])}</option>' for key in choices)
    return (f'<div class="sort-by" data-sort-table="table-{esc(category_id)}" hidden>'
            f'<label for="{select_id}">Sort by</label>'
            f'<select id="{select_id}" aria-controls="table-{esc(category_id)}">{options}</select></div>\n')


# The groups of the filter bar (the person's request, 2026-12-13), each computed from data the page already shows.
FILTER_LABELS = {
    "pq-production": "Post-quantum accounts in production",
    "privacy": "Privacy chains",
    "layer2": "Layer 2s and Bitcoin layers",
    "pow": "Proof-of-work",
    "top10": "In the market-cap top 10",
}
assert set(FILTER_LABELS) == set(TABLE_FILTERS)


def _privacy_chain_ids(site: Site) -> set[str]:
    """The chains the Privacy protocols page names as privacy chains tracked here (its `see_also`)."""
    see_also = (site.categories.get("privacy-protocols") or {}).get("see_also") or {}
    return {link.get("entry", "") for link in see_also.get("links", []) if link.get("category") == "chains"}


def _in_market_top10(rank: int | None) -> bool:
    """The "Top 10" button's test: a market-cap rank of 10 or better."""
    return rank is not None and rank <= 10


def level_group(layer: str, level: str) -> str:
    """The filter group of one level of one layer (log D241). The overview chart's segments and the table's rows both
    name their groups through this function, so a segment can never offer a group the rows do not carry."""
    return f"level-{layer}-{level}"


def _filter_groups(entry: dict, filters: list[str], market_rank: MarketRank | None, site: Site,
                   layers_shown: list[str]) -> list[str]:
    layers = entry.get("layers") or {}
    kind = entry.get("kind") or ""
    consensus = layers.get("consensus") or {}
    rank = market_rank.by_entry.get(entry.get("id", "")) if market_rank else None
    tests = {
        "pq-production": lambda: (layers.get("accounts") or {}).get("level") == "production",
        "privacy": lambda: entry.get("id") in _privacy_chain_ids(site),
        "layer2": lambda: kind.startswith("L2") or kind == "Bitcoin layer",
        "pow": lambda: consensus.get("level") == "na" and "proof-of-work" in consensus.get("text", ""),
        "top10": lambda: _in_market_top10(rank),
    }
    named = [filter_id for filter_id in filters if tests[filter_id]()]
    # The computed groups: one per layer the page shows, for the level this row holds there. `pq-production` stays a
    # named button of its own (the person's request, 2026-12-13); it is now one of these groups as well.
    levels = [level_group(layer, (layers.get(layer) or {}).get("level", ""))
              for layer in layers_shown if (layers.get(layer) or {}).get("level")]
    return named + levels


def _filter_bar(category_id: str, filters: list[str], groups: dict[str, list[str]], total: int,
                layers: list[str] | None = None, category: dict | None = None) -> str:
    """Buttons that show one group of rows (site.js); hidden without the script, when every row shows.

    The bar is on the one page that names `filters`, which is Blockchains. The draft put a group of level buttons
    on every category page and the maintainer refused it: on a page of four to twenty rows the buttons take more
    room than the rows they would filter (log D403, refused 2026-12-25). The level groups stay where the 101 rows
    are."""
    counts = {filter_id: sum(filter_id in found for found in groups.values()) for filter_id in filters}
    shown = [filter_id for filter_id in filters if counts[filter_id]]
    level_groups = _level_filter_groups(layers or [], category or {}, groups) if filters else ""
    if not shown and not level_groups:
        return ""
    buttons = [f'<button type="button" data-filter="" aria-pressed="true">All ({total})</button>']
    buttons += [
        f'<button type="button" data-filter="{esc(filter_id)}" aria-pressed="false">{esc(FILTER_LABELS[filter_id])} ({counts[filter_id]})</button>'
        for filter_id in shown
    ]
    return (
        f'<div class="table-filter" data-filter-table="table-{esc(category_id)}" hidden>'
        f'<p class="table-filter-label" id="filter-label-{esc(category_id)}">Show only:</p>'
        f'<div role="group" aria-labelledby="filter-label-{esc(category_id)}">{"".join(buttons)}</div>'
        f'{level_groups}'
        f'<p class="table-filter-count" aria-live="polite"></p></div>\n'
    )


def _level_filter_groups(layers: list[str], category: dict, groups: dict[str, list[str]]) -> str:
    """One group of buttons per layer: the levels that layer holds, in the legend's order, each with its count."""
    entries = category.get("entries", [])
    out = []
    for layer in layers:
        counted = _layer_level_counts(entries, layer)
        if len(counted) < 2:  # one level for every row is not a choice
            continue
        buttons = "".join(
            f'<button type="button" data-filter="{esc(level_group(layer, level))}" aria-pressed="false">'
            f'<span class="shape" aria-hidden="true">{esc(LEGEND[level].shape)}</span> '
            f'{esc(LEGEND[level].word)} ({count})</button>'
            for level, count in counted if any(level_group(layer, level) in found for found in groups.values())
        )
        if buttons:
            label = esc(_layer_label(layer))
            out.append(f'<div class="level-filter" role="group" aria-label="{label}">'
                       f'<span class="level-filter-layer" aria-hidden="true">{label}</span>{buttons}</div>')
    if not out:
        return ""
    # Folded on phones (the maintainer's choice, log D463): written open, so the bar looks as before at every width
    # wider than 40rem, where the stylesheet hides the summary; site.js closes it below 40rem, where the groups stood
    # between the reader and the first row. The whole bar is shown only by the script, so the fold needs nothing more.
    return ('<details class="level-filters" open><summary>Filter by level</summary>'
            f'{"".join(out)}</details>')


def _rank_attribution(category_id: str, site: Site, ctx: PageContext) -> str:
    """CoinMarketCap's required attribution, under the ranked table only (#D5)."""
    if _market_rank(category_id, site) is None:
        return ""
    return f'<p class="attribution">{external_link(CMC_ATTRIBUTION_URL, "Data provided by CoinMarketCap.com")}</p>'


def _extra_headings(wanted: tuple[str, ...], shown_columns: list[str]) -> str:
    return "".join(_extra_heading_list(wanted, shown_columns))


def _extra_heading_list(wanted: tuple[str, ...], shown_columns: list[str]) -> list[str]:
    """Every extra column folds into the panel, so `in-panel` is applied here rather than by the caller.

    It used to be the caller's job, and only one of the two callers did it: `COLUMNS_AFTER_LAYERS` was marked and
    `COLUMNS_AFTER_NAME` was not. The stylesheet hides a folded column's cells by `data-label`, so the heading that
    missed the class stayed — and `cdn` rendered a "Country (headquarters)" header over a column with no cells
    under it. Marking the heading here means a new extra column cannot repeat it (log D432)."""
    return [_in_panel(_sortable_heading(esc(EXTRA_COLUMN_HEADINGS[column])))
            for column in wanted if column in shown_columns]


def _extra_cells(wanted: tuple[str, ...], shown_columns: list[str], entry: dict, site: Site, ctx: PageContext) -> list[str]:
    return [_extra_cell(column, entry, site, ctx) for column in wanted if column in shown_columns]


def _extra_cell(column: str, entry: dict, site: Site, ctx: PageContext) -> str:
    """One company column's cell: a country with the city under it, or the customer action with its note.

    Neither carries a status badge, deliberately: the badge is the site's one signal for a level, and a reader who
    met one in a column that holds a country would read the country as a level (D92)."""
    label = f'data-label="{esc(EXTRA_COLUMN_HEADINGS[column])}"'
    value = entry.get(EXTRA_COLUMNS[column])
    if column == "country":
        country = str(value or "")
        # The second line: what else a reader needs before reading the country as the jurisdiction, such as the
        # parent company and the country it answers to (Imperva is Thales's, in France).
        under = f'<br><span class="kind-of">{esc(entry["country_note"])}</span>' if entry.get("country_note") else ""
        return f'<td {label} data-sort="{esc(country.casefold())}">{esc(country)}{under}</td>'
    action = value if isinstance(value, dict) else {}
    word = str(action.get("value", ""))
    refs = "".join(ref_marker(ref_id, site, ctx) for ref_id in action.get("refs", []))
    note = f'<br><span class="kind-of">{text(action["note"], site, ctx)}</span>' if action.get("note") else ""
    return f'<td {label} data-sort="{esc(word)}"><strong>{esc(word)}</strong>{refs}{note}</td>'


def _status_row(
    entry: dict, layers: list[str], show_today: bool, market_rank: MarketRank | None, site: Site, ctx: PageContext,
    show_stage: bool = False, groups: list[str] | None = None, shown_columns: list[str] | None = None,
    upgrade_counts: dict[str, int] | None = None, today_heading: str = TODAY_HEADING_DEFAULT,
    chain_page: bool = False, show_usable_today: bool = False,
) -> str:
    shown_columns = shown_columns or []
    # Usable today on the Blockchains rows only (pq-improvement-report#D18, #D30); the ranked page is that page.
    usable = _usable_today_words(entry) if show_usable_today else ""
    cells = []
    if market_rank:
        rank = market_rank.by_entry.get(entry.get("id", ""))
        shown = str(rank) if rank is not None else '<span class="muted">unranked</span>'
        cells.append(f'<td data-label="{RANK_HEADING}" data-sort="{rank if rank is not None else ""}">{shown}</td>')
    # The same test the details section itself applies, so the link appears exactly where the section does (#D286).
    cells.append(_name_cell(entry, site, ctx,
                            filter_text=_row_filter_text(entry, layers, market_rank, site, shown_columns, usable),
                            usable=usable,
                            show_details=has_details(entry, site, ctx, layers,
                                                     (upgrade_counts or {}).get(entry.get("id", ""), 0),
                                                     chain_page=chain_page)))
    cells += _extra_cells(COLUMNS_AFTER_NAME, shown_columns, entry, site, ctx)
    entry_id = entry.get("id", "")
    cells += [
        _layer_cell((entry.get("layers") or {}).get(layer), site, ctx, _key_tech(entry, site, ctx) if layer == KEY_TECH_LAYER else "",
                    more_href=f"#e-{entry_id}-{layer}", label=_layer_label(layer), row_name=entry.get("name", entry_id),
                    suffix=ready_badge(entry, ctx) if layer == READY_BADGE_LAYER else "")
        for layer in layers
    ]
    cells += _extra_cells(COLUMNS_AFTER_LAYERS, shown_columns, entry, site, ctx)
    if "uses" in entry:
        cells.append(f'<td data-label="PQ schemes">{_uses(entry["uses"], site, ctx)}</td>')
    else:
        cells.append(f'<td data-label="PQ schemes">{_algorithm_links(entry.get("schemes", []), "none", site, ctx)}{_params(entry)}</td>')
    if show_today:
        # An empty `today` means the source does not say, not that the entry uses no signature.
        cells.append(f'<td data-label="{esc(today_heading)}">{_algorithm_links(entry.get("today", []), "not stated", site, ctx)}</td>')
    milestone = entry.get("milestone")
    cells.append(f'<td data-label="Next milestone" data-sort="{esc(_milestone_sort(milestone))}">'
                 f'{_milestone(milestone, site, ctx)}{_upgrade_path_link(entry)}</td>')
    if show_stage:
        cells.append(_stage_cell(entry.get("rollup_stage") or {}, site, ctx))
    data_groups = f' data-groups="{esc(" ".join(groups))}"' if groups else ""
    return f'<tr id="row-{esc(entry_id)}"{data_groups}>' + "".join(cells) + "</tr>"


def fold_for_filter(text: str) -> str:
    """The "Filter rows" folding (pq-readability-nav#D14): accents, case and punctuation forgiven, one space between words.

    site.js folds the typed words the same way (`foldForFilter`): NFKD, combining marks dropped, `lower()` (not
    `casefold`, which JavaScript lacks), then every character that is not a letter or a digit dropped inside each word.
    """
    decomposed = unicodedata.normalize("NFKD", text)
    lowered = "".join(char for char in decomposed if not unicodedata.category(char).startswith("M")).lower()
    words = ("".join(char for char in word if unicodedata.category(char)[0] in "LN") for word in lowered.split())
    return " ".join(word for word in words if word)


def _row_filter_text(entry: dict, layers: list[str], market_rank: MarketRank | None, site: Site,
                     shown_columns: list[str] | None = None, usable: str = "") -> str:
    """The words a row shows, folded, for the "Filter rows" box (#D43): never the full texts behind a short line.
    Usable today and the `via` tag are among them, with no filter button of their own (pq-improvement-report#D29)."""
    words = [entry.get("name", ""), entry.get("kind", "")]
    if usable:
        words.append(f"{USABLE_TODAY_HEADING} {usable}")
    for column in shown_columns or []:
        value = entry.get(EXTRA_COLUMNS[column])
        if column == "country":
            words += [str(value or ""), entry.get("country_note", "")]
        elif isinstance(value, dict):
            words += [str(value.get("value", "")), plain_text(value.get("note", ""), site)]
    if market_rank and market_rank.by_entry.get(entry.get("id", "")) is not None:
        words.append(str(market_rank.by_entry[entry.get("id", "")]))
    for layer in layers:
        cell = (entry.get("layers") or {}).get(layer) or {}
        level = LEGEND.get(cell.get("level", ""))
        words += [level.word if level else "", TESTING_WHERE.get(cell.get("where", ""), ""),
                  ACCOUNTS_VIA.get(cell.get("via", ""), ""), plain_text(cell.get("short") or cell.get("text", ""), site)]
    for use in entry.get("uses", []):
        words += [use.get("params") or site.algorithms.get(use.get("scheme", ""), {}).get("name", use.get("scheme", "")), use.get("purpose", "")]
    for key in ("schemes", "today"):
        words += [site.algorithms.get(algo_id, {}).get("name", algo_id) for algo_id in entry.get(key, [])]
    words.append(entry.get("params", ""))
    milestone = entry.get("milestone") or {}
    words += [plain_text(milestone.get("text", ""), site), str(milestone.get("date", ""))]
    return fold_for_filter(" ".join(words))


def _row_facts(entry: dict, usable: str) -> str:
    """The lines under a row's name: its Usable today answer on Blockchains (pq-improvement-report#D30), then when the
    row was last checked, on every category (#D10, #D31). The "Sort by" control reads the checked date from here."""
    lines = ""
    if usable:
        lines += (f'<br><span class="usable-today">{USABLE_TODAY_HEADING}: '
                  f'<strong>{esc(usable)}</strong></span>')
    if entry.get("as_of"):
        lines += f'<br><span class="row-checked">{CHECKED_WORD} {time_tag(entry["as_of"])}</span>'
    return lines


def _name_cell(entry: dict, site: Site, ctx: PageContext, filter_text: str = "", show_details: bool = True,
               usable: str = "") -> str:
    """The row heading: the name, which opens the row's details, then its kind; it also carries the words the
    "Filter rows" box matches (#D43).

    **The name is the details link** (#D378): clicking a row's name moves to its section on the same page, where the
    project's own website is cited beside its other channels. It used to leave the site for that website, which took
    a reader off the tracker at the one click they make most. The link keeps the `to-details` class it had when it
    was a separate word, because the class is what names what the link does, and the word itself is gone: a second
    link to the same anchor would have been another tab stop on every one of 338 rows.

    A row with no details section to lead to gets its name as plain text (#D286), which is why the predicate still
    decides this cell."""
    name_text = entry.get("name", entry.get("id", ""))
    if show_details:
        name = (f'<a class="to-details" href="#e-{esc(entry.get("id", ""))}">{esc(name_text)}'
                f'<span class="visually-hidden">: details</span></a>')
    else:
        name = esc(name_text)
    kind = f'<br><span class="kind-of">{esc(entry["kind"])}</span>' if entry.get("kind") else ""
    words = f' data-filter-text="{esc(filter_text)}"' if filter_text else ""
    return (f'<th scope="row" data-sort="{esc(name_text.casefold())}"{words}>{name}{kind}{_row_facts(entry, usable)}'
            f'{_row_see_also(entry, site, ctx)}</th>')


def _row_link(category_id: str, row_id: str, site: Site, ctx: PageContext) -> str:
    """A link to a row of another (or this) category page, with that row's name."""
    rows = {row.get("id"): row for row in (site.categories.get(category_id) or {}).get("entries", [])}
    label = esc(rows.get(row_id, {}).get("name", row_id))
    href = f'#row-{esc(row_id)}' if ctx.path == f"{category_id}.html" else f'{ctx.link(f"{category_id}.html")}#row-{esc(row_id)}'
    return f'<a href="{href}">{label}</a>'


def _row_see_also(entry: dict, site: Site, ctx: PageContext) -> str:
    """The same organisation's row on another page (#D45: Coinbase's exchange and custody rows link each other)."""
    links = [
        f'{_row_link(item["category"], item["id"], site, ctx)} ({esc(CATEGORY_TITLES.get(item["category"], item["category"]))})'
        for item in entry.get("see_also", []) if isinstance(item, dict) and item.get("category") and item.get("id")
    ]
    return f'<br><span class="see-also">See also: {", ".join(links)}</span>' if links else ""


def _stage_cell(stage: dict, site: Site, ctx: PageContext) -> str:
    """A rollup's ETHBEAT stage, or "not listed (checked date)" (see README, "Rollup stage")."""
    label = f'data-label="{esc(STAGE_HEADING)}"'
    if "stage" not in stage:
        return f'<td {label} data-sort=""><span class="muted">not listed (checked {time_tag(stage.get("not_listed", ""))})</span></td>'
    refs = "".join(ref_marker(ref_id, site, ctx) for ref_id in stage.get("refs", []))
    listed = f'<br><span class="kind-of">as {esc(stage.get("project", ""))}, {time_tag(stage.get("as_of", ""))}</span>'
    return f'<td {label} data-sort="{esc(str(stage["stage"]))}">Stage {esc(str(stage["stage"]))}: {esc(stage.get("label", ""))}{refs}{listed}</td>'


def _stage_note(category: dict, site: Site, ctx: PageContext) -> str:
    """Under a table with a stage column: a decentralisation stage, not a PQ level, and the source's caveat."""
    note = category.get("stage_note")
    return prose(note["text"], site, ctx, refs=note.get("refs", []), css="legend-note stage-note") if note else ""


def _legend_note(category: dict, site: Site, ctx: PageContext) -> str:
    """What the category's columns and levels mean, when the generic legend is not enough (#D41)."""
    note = category.get("legend_note")
    return prose(note, site, ctx, css="legend-note") if note else ""


def _key_tech(entry: dict, site: Site, ctx: PageContext) -> str:
    """The key-technology label, then the vendor rows the entry's own source names (#D41)."""
    if not entry.get("key_tech"):
        return ""
    named = "".join(
        f"; {VENDOR_LINK_LABELS[key]}: " + ", ".join(_row_link(target, row_id, site, ctx) for row_id in entry[key])
        for key, target in VENDOR_LINK_CATEGORIES.items() if entry.get(key)
    )
    return f'<span class="key-tech">Key technology: {esc(KEY_TECH_LABELS.get(entry["key_tech"], entry["key_tech"]))}{named}</span><br>'


def _layer_cell(
    cell: dict | None, site: Site, ctx: PageContext, prefix: str = "", *, more_href: str, label: str, row_name: str,
    suffix: str = "",
) -> str:
    """The badge, the `where` tag, the `via` tag, then the cell's text with its references; or, when the cell has a `short` line,
    that line and a "more" link to the full text in the row's details (pq-readability-hw-staking#D2)."""
    data_label = f'data-label="{esc(label)}"'
    if not cell:
        return f'<td {data_label} data-sort="">{prefix}<span class="muted">not recorded</span></td>'
    level_sort = LEVEL_SORT.get(cell.get("level", ""), "")
    tag = TESTING_WHERE.get(cell.get("where", ""))
    where = f' <span class="where">({esc(tag)})</span>' if tag else ""
    # Level, then `where`, then `via`: "Testing (testnet) · contracts only" (pq-improvement-report#D25, #D39).
    via_tag = ACCOUNTS_VIA.get(cell.get("via", ""))
    via = f' <span class="via">\u00b7 {esc(via_tag)}</span>' if via_tag else ""
    if cell.get("short"):
        more = (f'<a class="more" href="{esc(more_href)}">more'
                f'<span class="visually-hidden">: {esc(row_name)}, {esc(label)}</span></a>')
        shown = f'<span class="short">{text(cell["short"], site, ctx)}</span> {more}'
    else:
        shown = text_with_refs(cell, site, ctx)
    tail = f"<br>{suffix}" if suffix else ""
    return f'<td {data_label} data-sort="{level_sort}">{prefix}{status_badge(cell.get("level", ""))}{where}{via}<br>{shown}{tail}</td>'


def _algorithm_links(algo_ids: list[str], when_empty: str, site: Site, ctx: PageContext) -> str:
    links = [
        f'<a href="{ctx.link(f"algorithms/{esc(algo_id)}.html")}">{esc(site.algorithms.get(algo_id, {}).get("name", algo_id))}</a>'
        for algo_id in algo_ids
    ]
    return ", ".join(links) if links else f'<span class="muted">{esc(when_empty)}</span>'


def _uses(uses: list[dict], site: Site, ctx: PageContext) -> str:
    """One short line per use: "ML-DSA-65: transaction signing, testing", then its references (#D53)."""
    if not uses:
        return '<span class="muted">none published</span>'
    lines = []
    for use in uses:
        scheme = use.get("scheme", "")
        if scheme == USE_SCHEME_NOT_NAMED:
            name = esc(use.get("params") or "Algorithm not named")
        else:
            label = use.get("params") or site.algorithms.get(scheme, {}).get("name", scheme)
            name = f'<a href="{ctx.link(f"algorithms/{esc(scheme)}.html")}">{esc(label)}</a>'
        refs = "".join(ref_marker(ref_id, site, ctx) for ref_id in use.get("refs", []))
        lines.append(f'<li>{name}: {esc(use.get("purpose", ""))}, {esc(use.get("status", ""))}{refs}</li>')
    return f'<ul class="uses">{"".join(lines)}</ul>'


def _uses_legend(category: dict) -> str:
    """The purposes a use may name, under a table whose rows carry `uses` (#D53)."""
    if not any("uses" in entry for entry in category.get("entries", [])):
        return ""
    purposes = "; ".join(esc(purpose) for purpose in USE_PURPOSES)
    return (f'<p class="legend-note">PQ schemes column: each line is an algorithm (or its parameter set), what the source '
            f'says it is used for, and its status (in production, live, partly live, testing, planned or research). Purposes: {purposes}; or other, with a word.</p>')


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
    # pq-plan73#R4, D28, D44: the build writes this date, so it goes through `time_tag` like every other.
    when = f' <span class="when">({time_tag(milestone["date"])})</span>' if milestone.get("date") else ""
    return text_with_refs(milestone, site, ctx) + when


def _upgrade_path_link(entry: dict) -> str:
    """The milestone cell's link to the row's upgrade path, when it has one (pq-provider-split-paths#D15)."""
    if not entry.get("path"):
        return ""
    entry_id = entry.get("id", "")
    return (f'<br><a class="path-link" href="#e-{esc(entry_id)}-path">Upgrade path'
            f'<span class="visually-hidden">: {esc(entry.get("name", entry_id))}</span></a>')


def _path_date(date: str) -> str:
    """A step's date as read: "2027-Q2" -> "Q2 2027", "2027-06" -> "June 2027", "2027"; "" -> "No date"."""
    if not date:
        return "No date"
    year, _, part = date.partition("-")
    if part.startswith("Q"):
        return f"{part} {year}"
    if part:
        return f"{calendar.month_name[int(part)]} {year}"
    return year


def _upgrade_path(entry: dict, site: Site, ctx: PageContext) -> str:
    """The row's upgrade path as a numbered list item of its details (pq-provider-split-paths#D15): each step's badge,
    date, text and refs, its layer in brackets (none for "other"), then what the plan says of keys that never move."""
    steps = entry.get("path") or []
    if not steps:
        return ""
    entry_id = entry.get("id", "")
    path_refs = list(dict.fromkeys(ref_id for step in steps for ref_id in step.get("refs", [])))
    published = "".join(ref_marker(ref_id, site, ctx) for ref_id in path_refs)
    items = []
    for step in steps:
        layer = step.get("layer", "")
        layer_name = "" if layer == PATH_OTHER_LAYER else f' <span class="path-layer">({esc(_layer_label(layer))})</span>'
        items.append(f'<li>{status_badge(step.get("level", ""))} <span class="when">{esc(_path_date(step.get("date", "")))}</span>: '
                     f'{text_with_refs(step, site, ctx)}{layer_name}</li>')
    old_keys = entry.get("old_keys") or {}
    # `old_keys` is a prose field (#D428): a string stays the single paragraph it has always been, and a list becomes
    # a lead sentence and bullets, which is what D60 asks of a paragraph carrying parallel items. The label still
    # opens that first sentence, so the block reads and renders as it did for a row that needs no split.
    closing = prose(old_keys.get("text", ""), site, ctx, refs=old_keys.get("refs", []),
                    prefix="Keys that never move: ")
    # Who ordered the steps. Most rows' own project published its path; where no single body did, the row says so in
    # `path_by` (D443), such as Bitcoin's separate draft proposals, and the default would credit an order to nobody.
    by = entry.get("path_by") or f'as published by {entry.get("name", entry_id)}'
    # Also rendered by the dedicated chain pages, under the public name `upgrade_path_item` below (D381).
    return (f'<li class="upgrade-path" id="e-{esc(entry_id)}-path"><strong>Upgrade path</strong> '
            f'({esc(by)}{published}):'
            f'<ol>{"".join(items)}</ol>'
            f'{closing}</li>')


upgrade_path_item = _upgrade_path  # read by render/chain_pages.py (D381)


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


def _details(category_id: str, category: dict, site: Site, ctx: PageContext) -> str:
    layers = category.get("layers", [])
    # Only a chains row links its node and client releases (pq-plan73#D48); every other category has none.
    upgrade_counts = site.node_upgrade_counts() if category_id == RANK_CHAINS else {}
    # A row with nothing to show renders no section at all (#D286), so the empty strings are dropped here.
    sections = [
        section for entry in category.get("entries", [])
        if (section := _entry_details(entry, site, ctx, layers, _node_upgrades_line(entry, upgrade_counts, ctx),
                                     _chain_page_line(entry, category_id, ctx)))
    ]
    return "<h2>Details</h2>\n" + "\n".join(sections) if sections else ""


def _node_upgrades_note(category_id: str, site: Site, ctx: PageContext) -> str:
    """The line above the chains table that leads to the Node upgrades page (pq-plan73#D12, US7): its count of cited
    releases once the data holds any, and the link alone while it is empty. Only the chains category has one."""
    if category_id != RANK_CHAINS:
        return ""
    counts = site.node_upgrade_counts()
    listed = sum(counts.values())
    how_many = (f" {listed} release{'s' if listed != 1 else ''} on {len(counts)} "
                f"chain{'s' if len(counts) != 1 else ''} are listed there.") if listed else ""
    return (
        f'<p class="node-upgrades-note">Node and client releases that turn post-quantum work on, with their dates '
        f'and sources, are on the <a href="{esc(ctx.link(NODE_UPGRADES_PAGE))}">Node upgrades page</a>.{how_many}</p>'
    )


def _node_upgrades_line(entry: dict, upgrade_counts: dict[str, int], ctx: PageContext) -> str:
    """"Node upgrades: n" in a chains row's details, linking that chain's heading on the Node upgrades page
    (pq-plan73#D48); a row with no entry of its own gets no line."""
    chain_id = entry.get("id", "")
    count = upgrade_counts.get(chain_id, 0)
    if not count:
        return ""
    href = esc(ctx.link(f"{NODE_UPGRADES_PAGE}#chain-{chain_id}"))
    return f'<li><a href="{href}">Node upgrades: {count}</a></li>'


def _chain_page_line(entry: dict, category_id: str, ctx: PageContext) -> str:
    """The first item of a row's details where that chain has a page of its own (D381): the link the maintainer asked
    for, "a link toward this page in the corresponding details of the blockchain".

    First in the list, because it is the one item that leads somewhere the details cannot take a reader, and a reader
    who clicked the row's name is looking for more than the table held. It is not a reference and carries no dates:
    the page it leads to is built from this very row, so it supports no claim this row does not already cite."""
    page_path = CHAIN_PAGES.get(entry.get("id", "")) if category_id == RANK_CHAINS else None
    if not page_path:
        return ""
    name = esc(entry.get("name", entry.get("id", "")))
    return (f'<li class="chain-page-link"><a href="{esc(ctx.link(page_path))}">{name} in detail: the proposals, the '
            f"schemes and the figures on one page</a></li>")


def _old_keys_line(entry: dict, site: Site, ctx: PageContext) -> str:
    """"Old keys" in a row's details: what the migration the chain offers does to an account's classical key, as the
    label and then the project's own answer. The question is PQ Tracker's, credited on the About page; it is a line in
    the details and not a ninth column, because only the rows with a migration can answer it and 63 of 90 would carry
    the same cell. A row without the field gets no line.

    It carries its class before its id, as the upgrade-path block does, so that it is not read as one of the row's
    layer anchors: those are `e-<id>-<layer>`, they come first in the list, and the cells' "more" links point at
    them (#D2)."""
    cell = entry.get("legacy_keys") or {}
    if not cell.get("text"):
        return ""
    return (f'<li class="old-keys" id="e-{esc(entry.get("id", ""))}-old-keys"><strong>Old keys:</strong> '
            f'<span class="old-keys-label">{esc(cell.get("label", ""))}</span> \u2014 '
            f'{text_with_refs(cell, site, ctx)}</li>')


old_keys_item = _old_keys_line  # read by render/chain_pages.py (D381)


def _details_items(entry: dict, site: Site, ctx: PageContext, layers: list[str] | None = None,
                   node_upgrades_line: str = "", chain_page_line: str = "") -> str:
    """The list items of a row's details, in the order the section shows them: first `chain_page_line`, the link to
    this chain's own page where it has one (D381), then the full text of each layer the table shows as a short line
    (#D2), in the page's layer order (the row's own when not given), then its "Old keys" answer where it has one,
    then its upgrade path (pq-provider-split-paths#D15), then its "Ready for users" checklist
    (pq-readability-nav#D17), then the details, then `node_upgrades_line` where the row has node or client releases
    (pq-plan73#D48)."""
    entry_id = entry.get("id", "")
    cells = entry.get("layers") or {}
    layers = list(cells) if layers is None else layers
    full_texts = "".join(
        f'<li id="e-{esc(entry_id)}-{esc(layer)}"><strong>{esc(_layer_label(layer))}:</strong> {text_with_refs(cells[layer], site, ctx)}</li>'
        for layer in layers if (cells.get(layer) or {}).get("short")
    )
    return chain_page_line + full_texts + _old_keys_line(entry, site, ctx) + _upgrade_path(entry, site, ctx) + ready_block(entry, site, ctx) + "".join(
        f"<li>{text_with_refs(detail, site, ctx)}</li>" for detail in entry.get("details", [])) + node_upgrades_line


def has_details(entry: dict, site: Site, ctx: PageContext, layers: list[str] | None = None,
                upgrade_count: int = 0, chain_page: bool = False) -> bool:
    """Whether the row's details section would carry anything a reader clicked "details" for (#D286).

    Content is a layer's full text, an "Old keys" answer, an upgrade path, a "Ready for users" checklist, a detail,
    a node-upgrades link, a link to the chain's own page (D381), a figure, or the row's channels — which now include
    the project's own website (#D378).
    The heading, the as-of line and the back-link are not: a row with nothing else gets neither the section nor the
    link, so no "details" link is a dead end.

    **A website counts for the reason D286 gave for counting a channel:** it appears nowhere else on the site now
    that the row's name leads to the section instead of leading off it, so a reader who clicks the name and gets
    the project's own address has been told something. The five rows D286 left without a section regain one for
    exactly that.

    **This reads the data and renders nothing, on purpose.** Rendering a cell is not free of side effects: a
    reference marker takes the next number on the page from `ctx.cite`, and a term's popover takes the next id, both
    in call order. Rendering the details here to look at them would number every reference in the details before the
    table's own, renumbering the markers a reader sees and the ids the popovers use. The conditions below mirror
    `_details_items`, `_channels` and `figures_at` one for one, and `tests/test_details_not_empty.py` asserts on
    every page that the link and the section agree, so the two cannot drift apart unnoticed."""
    cells = entry.get("layers") or {}
    channels = entry.get("channels") or {}
    # `site` is None in the unit tests that render one fragment, as it is for `figures_at`: no site, no diagrams.
    figures = diagram_placements(site, ctx.path, f'entry:{entry.get("id", "")}') if site is not None else []
    return bool(
        any((cells.get(layer) or {}).get("short") for layer in (list(cells) if layers is None else layers))
        or (entry.get("legacy_keys") or {}).get("text")
        or entry.get("path")
        or entry.get("ready")
        or entry.get("details")
        or upgrade_count
        or chain_page
        or entry.get("url")
        or channels.get("x")
        or channels.get("blog")
        or figures
    )


def _entry_details(entry: dict, site: Site, ctx: PageContext, layers: list[str] | None = None,
                   node_upgrades_line: str = "", chain_page_line: str = "") -> str:
    """The row's details: the items `_details_items` lists, then its figures, then a link back to the row (#D10),
    under the row's name, its as-of line and its channels. A row whose section would carry nothing but that heading,
    that as-of line and that back-link gets no section at all (#D286); `has_details` is the same test."""
    entry_id = entry.get("id", "")
    items = _details_items(entry, site, ctx, layers, node_upgrades_line, chain_page_line)
    channels = _channels(entry)
    figures = figures_at(ctx.path, f"entry:{entry_id}", site, ctx)
    if not (items or channels or figures):
        return ""
    listing = f"<ul>{items}</ul>" if items else ""
    back = (f'<p class="back-to-table"><a href="#row-{esc(entry_id)}">Back to the table'
            f'<span class="visually-hidden">: {esc(entry.get("name", entry_id))}</span></a></p>')
    return (
        f'<section class="entry" id="e-{esc(entry_id)}">'
        f'<h3>{esc(entry.get("name", ""))}</h3>'
        f'<p class="as-of">As of {time_tag(entry.get("as_of", ""))}.</p>{channels}{listing}{figures}{back}</section>'
    )


def _channels(entry: dict) -> str:
    """The row's own website, X account and blog, as text links (N5 "verified only, per row"; #D46: no logos).

    The website is the row's `url`, and it is cited here rather than on the row's name (#D378). It is not a
    reference and carries no dates: like the X account and the blog, it supports no statement the row makes — it
    says where the project is, and the sources that carry the claims are the numbered markers in the cells."""
    channels = entry.get("channels") or {}
    links = []
    if entry.get("url"):
        links.append(external_link(entry["url"], "Website"))
    if channels.get("x"):
        handle = channels["x"]
        links.append("X " + external_link(X_PROFILE + handle.removeprefix("@"), esc(handle)))
    if channels.get("blog"):
        links.append(external_link(channels["blog"], "Blog"))
    return f'<p class="channels">Channels: {" · ".join(links)}</p>' if links else ""


def _item_list(heading: str, anchor: str, items: list[dict], site: Site, ctx: PageContext) -> str:
    if not items:
        return ""
    listing = "".join(f"<li>{item_html(item, site, ctx)}</li>" for item in items)
    return f'<h2 id="{anchor}">{esc(heading)}</h2>\n<ul>{listing}</ul>'
