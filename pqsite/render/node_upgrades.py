"""The Node upgrades page, `node-upgrades.html` (pq-plan73#D12): every cited post-quantum node or client release and
network activation, newest first, grouped under the chain it belongs to.

The entries come from `data/node-upgrades/<group>.json` through the loader and checks of `sitedata` (#D17, #D41):
this module reads them, it validates nothing of its own. Each chain's heading carries the anchor `chain-<row id>`,
so a chains row can link straight to its releases (#D48). A group whose file is still empty simply adds no chain.

An entry that names a `release_ref` has its version linked to that release's page (`_version_cell`); the rest keep
the version as text, since not every version a chain ships is a release anyone can open.
"""

from __future__ import annotations

from datetime import date

from ..sitedata import Site
from .base import (
    PageContext, breadcrumb_to, esc, external_link, page, plain_text, ref_list, ref_marker, table_scroll, text, time_tag,
)
from .category import fold_for_filter

PAGE_PATH = "node-upgrades.html"
TITLE = "Node upgrades"
CHAINS_CATEGORY = "chains"  # where a chain's name and its row come from
SECTION = ("networks", "Networks")  # the breadcrumb's middle crumb (#D48), the section the menu link sits in
LIST_ID = "node-upgrades"  # the filter box is built for the element with this id (#D37)
FILTER_NOUN = "upgrades"
# The idea for this page, credited on the page and in the decision log (#D71); its entries are built from each
# project's own sources, never from this tracker (#M5).
IDEA_SOURCE = ("https://www.alchemy.com/quantum-readiness", "Alchemy's Post-Quantum Readiness by Chain")
COLUMNS = (
    ("date", "Date"),
    ("client", "Client"),
    ("version", "Version"),
    ("enables", "What it enables"),
    ("network", "Network"),
    ("status", "Status"),
    ("refs", "Sources"),
)
ROW_HEADER = "client"
STATUS_WORDS = {"released": "Released", "activated": "Activated", "scheduled": "Scheduled"}
NETWORK_WORDS = {"mainnet": "Mainnet", "testnet": "Test network"}


def render(site: Site) -> dict[str, str]:
    ctx = PageContext(PAGE_PATH)
    by_chain = entries_by_chain(site)
    body = "\n".join(part for part in (
        _intro(site, ctx),
        _chain_list(by_chain, site, ctx) if by_chain else _nothing_listed_yet(),
        ref_list(site, ctx),
    ) if part)
    return {ctx.path: page(TITLE, body, site, ctx, above_title=breadcrumb_to(ctx, *SECTION, TITLE, PAGE_PATH))}


def entries_by_chain(site: Site) -> list[tuple[str, list[dict]]]:
    """(chains row id, its entries newest first), the chains themselves ordered by their newest entry (§4)."""
    ordered: dict[str, list[dict]] = {}
    for entry in site.node_upgrades_newest_first():
        chain = entry.get("chain")
        if isinstance(chain, str):
            ordered.setdefault(chain, []).append(entry)
    return list(ordered.items())


def newest_entry_date(site: Site, today: date | None = None) -> str:
    """The newest entry date the page can claim as its `<lastmod>` (D115): the newest that is not after the build
    day, since a `scheduled` entry is dated ahead and a page cannot have been changed in the future. "" when every
    entry is still ahead, or none carries a full date. `today` stands for the build day (tests pass one)."""
    build_day = (today or date.today()).isoformat()
    for entry in site.node_upgrades_newest_first():
        when = entry.get("date")
        if isinstance(when, str) and len(when) == 10 and when <= build_day:
            return when
    return ""


def _chain_name(chain_id: str, site: Site) -> str:
    """The chains row's own name; the row id itself when the row carries none."""
    entries = (site.categories.get(CHAINS_CATEGORY) or {}).get("entries", [])
    for entry in entries:
        if entry.get("id") == chain_id:
            return entry.get("name", chain_id)
    return chain_id


def _intro(site: Site, ctx: PageContext) -> str:
    """What the page covers and what it does not (#D41), and the credit for the idea, its own sentence (#D71)."""
    chains_page = esc(ctx.link(f"{CHAINS_CATEGORY}.html"))
    return (
        "<p>Node and client releases that turn post-quantum work on, grouped under the chain they belong to and "
        "newest first inside each chain. Chains are ordered by their own newest entry, so one whose next "
        "step is scheduled for next year comes above one that shipped last week.</p>\n"
        "<p>Each entry names the client and version, what the release enables, the network it ran on and the date "
        "its source gives. A release is not a migration: software that can do post-quantum work still has to be "
        "run, and a network still has to turn it on.</p>\n"
        "<p>The version links to that release where the project publishes one, on GitHub or on the project's own "
        "site. A version that names a protocol version, a fork or a genesis is not a release, and links nowhere."
        "</p>\n"
        "<p>The page holds releases dated from 13 August 2024, the day FIPS 203, 204 and 205 were published, on "
        "mainnet and on test networks; development networks are left out. Three words say how far one has come: "
        "<em>released</em>, the software is out; <em>activated</em>, the network turned it on; <em>scheduled</em>, a "
        f'dated activation still ahead. Where each chain stands overall is on the <a href="{chains_page}">'
        "Blockchains page</a>.</p>\n"
        f"<p>The idea for this page comes from {external_link(IDEA_SOURCE[0], esc(IDEA_SOURCE[1]))}. Its entries are built from each "
        "project's own sources and are copied from no other tracker.</p>"
    )


def _nothing_listed_yet() -> str:
    return '<p class="notice">No release is listed on this page yet.</p>'


def _chain_list(by_chain: list[tuple[str, list[dict]]], site: Site, ctx: PageContext) -> str:
    """Every chain's section inside the one container the filter box is built for (#D37): the box filters the rows
    of every chain at once, and a chain whose rows are all hidden folds away (its CSS rule)."""
    sections = "\n".join(_chain_section(chain_id, entries, site, ctx) for chain_id, entries in by_chain)
    return (
        f'<div class="node-upgrades" id="{LIST_ID}" data-filter-list data-filter-noun="{esc(FILTER_NOUN)}">\n'
        f"{sections}\n</div>"
    )


def _chain_section(chain_id: str, entries: list[dict], site: Site, ctx: PageContext) -> str:
    """One chain: its heading, anchored `chain-<row id>` so a chains row links to it (#D48), and its releases."""
    name = _chain_name(chain_id, site)
    heading = f'<h2 id="chain-{esc(chain_id)}">{esc(name)}</h2>'
    row_link = (f'<p class="chain-row-link"><a href="{esc(ctx.link(f"{CHAINS_CATEGORY}.html#row-{chain_id}"))}">'
                f'{esc(name)} on the Blockchains page</a></p>')
    rows = "\n".join(_entry_row(entry, name, site, ctx) for entry in entries)
    cells = "".join(f'<th scope="col">{esc(heading_text)}</th>' for _, heading_text in COLUMNS)
    table = (
        table_scroll(f"Node upgrades: {name}")
        + f'<table class="node-upgrades-table">\n<thead><tr>{cells}</tr></thead>\n<tbody>\n{rows}\n</tbody>\n</table></div>'
    )
    return f'<section class="node-upgrades-chain">{heading}{row_link}\n{table}</section>'


def _entry_row(entry: dict, chain_name: str, site: Site, ctx: PageContext) -> str:
    """One release as a table row; below 40rem its cells read as a labelled card, each under its column's name
    (log D149), and the words the filter box matches ride on the row (#D37)."""
    shown = {key: _cell(key, entry, site, ctx) for key, _ in COLUMNS}
    cells = "".join(
        f'<th scope="row" data-label="{esc(heading)}">{shown[key]}</th>' if key == ROW_HEADER
        else f'<td data-label="{esc(heading)}">{shown[key]}</td>'
        for key, heading in COLUMNS
    )
    return f'<tr data-filter-item data-filter-text="{esc(_filter_text(entry, chain_name, site))}">{cells}</tr>'


def _version_cell(entry: dict, site: Site, ctx: PageContext) -> str:
    """The version, linked to its release where the entry names one in `release_ref`, plain text where it does not.

    The URL is read from that reference and never built from the version string: tags vary, repositories move, and
    several of these projects publish their release notes on their own documentation or changelog rather than on
    GitHub, so each one is looked up and stored (`sitedata._check_node_upgrade_release`, #D262). Where the release
    lives makes no difference to the link: #D262 chose no marker separating the two.

    The link's text is the version alone, and `external_link` gives it the site's own new-tab mark, so a linked
    version is told from a plain one by that mark and its underline rather than by colour (#D92).
    """
    shown = text(entry.get("version", ""), site, ctx)
    release = site.refs.get(entry.get("release_ref") or "")
    return external_link(release["url"], shown) if release else shown


def _cell(key: str, entry: dict, site: Site, ctx: PageContext) -> str:
    value = entry.get(key, "")
    if key == "date":
        return time_tag(value) if value else ""
    if key == "version":
        return _version_cell(entry, site, ctx)
    if key == "refs":
        return "".join(ref_marker(ref_id, site, ctx) for ref_id in entry.get("refs", []) if isinstance(ref_id, str))
    if key == "network":
        return esc(NETWORK_WORDS.get(value, value))
    if key == "status":
        return f'<span class="upgrade-status upgrade-{esc(value)}">{esc(STATUS_WORDS.get(value, value))}</span>'
    return text(value, site, ctx)


def _filter_text(entry: dict, chain_name: str, site: Site) -> str:
    """What the box matches on a row: the chain, the client and version, what it enables, the network and status."""
    words = [chain_name, str(entry.get("chain", "")), plain_text(str(entry.get("enables", "")), site)]
    words += [str(entry.get(key, "")) for key in ("client", "version", "network", "status", "date")]
    return fold_for_filter(" ".join(words))
