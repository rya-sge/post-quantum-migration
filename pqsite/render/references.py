"""The global References page, `references.html`: every source of every section, and where it is cited.

Grouped by reference file in the nav order (plan pq-roadmap-site §3.6, #D7). "Cited on" is read from the
pages the other groups render, so it always matches the reference lists those pages show.
"""

from __future__ import annotations

import re

from ..sitedata import CATEGORY_TITLES, NODE_UPGRADE_GROUPS, REFERENCE_PREFIXES, Site
from .base import REFERENCE_KIND_LABELS, PageContext, also_links, date_or_undated, esc, external_link, page, time_tag

PAGE_PATH = "references.html"

# Reference file -> section heading, in the nav order: the eight categories, then the reader sections.
SECTION_TITLES: dict[str, str] = {
    **CATEGORY_TITLES,
    "guidance": "Guidance and regulation",
    "timeline": "Timeline",
    # The Node upgrades page's three reference files (pq-plan73#D42)
    "node-upgrades-ethereum": "Node upgrades: Ethereum and its layer 2s",
    "node-upgrades-l1": "Node upgrades: other chains",
    "node-upgrades-pq": "Node upgrades: chains with post-quantum accounts",
    "learn": "Learn",
    "algorithms": "Algorithms",
    "terms": "Glossary",  # pq-readability-nav#D25
}

KIND_EXPLANATIONS = (
    ("official", "the organisation's own blog, documentation, security page or press release"),
    ("x", "a post on X by the organisation or one of its people"),
    ("code", "source code, a pull request or an issue in the project's own repository"),
    ("paper", "a research paper or a standard"),
    ("media", "a news report: a lead to the primary source, never the basis of a status"),
    ("third-party", "someone else's analysis of the organisation: a lead only"),
)

# Reference files whose section shows even before they hold a reference, so each Node upgrades group's file has its
# titled place from the start (pq-plan73#D42); any other file without references has no section.
SHOWN_WHEN_EMPTY = frozenset(group.reference_file for group in NODE_UPGRADE_GROUPS.values())

CITED_REF_LINK = re.compile(r'href="#ref-([^"]+)"')
PAGE_TITLE = re.compile(r"<h1>(.*?)</h1>", re.DOTALL)


def render(site: Site) -> dict[str, str]:
    ctx = PageContext(PAGE_PATH)
    citing_pages = _pages_citing_each_reference(site)
    body = [_intro(site, ctx)]
    for file_name, ref_ids in _references_by_file(site):
        body.append(_section(file_name, ref_ids, site, citing_pages, ctx))
    return {ctx.path: page("References", "\n".join(body), site, ctx)}


def _pages_citing_each_reference(site: Site) -> dict[str, list[tuple[str, str]]]:
    """Reference id -> [(page path, page title)] of every other page whose reference list holds it."""
    from . import PAGES  # imported here: the registry imports this module

    citing: dict[str, list[tuple[str, str]]] = {}
    for group, render_group in PAGES.items():
        if group == "references":
            continue
        for path, page_html in sorted(render_group(site).items()):
            title_match = PAGE_TITLE.search(page_html)
            title = title_match.group(1).strip() if title_match else path
            for ref_id in dict.fromkeys(CITED_REF_LINK.findall(page_html)):
                citing.setdefault(ref_id, []).append((path, title))
    return citing


ID_PARTS = re.compile(r"([A-Za-z]+)-0*(\d+)\Z")


def id_order(ref_id: str) -> tuple[str, int, str]:
    """A reference id's place in id order, by the number rather than by its text (D252).

    Sorting the ids as text puts CH-1000 before CH-0998, because "1" sorts before "9". The ids are short enough
    that this never showed until a section passed its 999th reference. An id that is not <prefix>-<number> keeps
    its text, after every numbered id of the same prefix."""
    parts = ID_PARTS.match(ref_id)
    if parts is None:
        return (ref_id, 0, ref_id)
    return (parts.group(1), int(parts.group(2)), "")


def _references_by_file(site: Site) -> list[tuple[str, list[str]]]:
    """(reference file, its reference ids in id order), the files in section order, unknown files last; a file
    without references only when SHOWN_WHEN_EMPTY."""
    by_file: dict[str, list[str]] = {file_name: [] for file_name in SHOWN_WHEN_EMPTY}
    for ref_id, file_name in site.ref_files.items():
        by_file.setdefault(file_name, []).append(ref_id)
    order = list(SECTION_TITLES) + sorted(set(by_file) - set(SECTION_TITLES))
    return [(file_name, sorted(by_file[file_name], key=id_order)) for file_name in order if file_name in by_file]


def _intro(site: Site, ctx: PageContext) -> str:
    kinds = "\n".join(
        f'<li><span class="kind kind-{esc(kind)}">{esc(REFERENCE_KIND_LABELS[kind])}</span>: {esc(meaning)}</li>'
        for kind, meaning in KIND_EXPLANATIONS
    )
    sections = " · ".join(
        f'<a href="#section-{esc(file_name)}">{esc(SECTION_TITLES.get(file_name, file_name))}</a>'
        for file_name, _ in _references_by_file(site)
    )
    return (
        f"<p>Every source the site cites ({len(site.refs)} references), grouped by the section whose data cites it. "
        "Each entry links to the source and back to the pages that cite it. A source cited in several sections "
        "can appear once in each.</p>\n"
        "<p>Each reference is marked with its kind:</p>\n"
        f'<ul class="kinds">\n{kinds}\n</ul>\n'
        "<p>A status on this site rests on primary sources (official, X, code, paper). Media reports and "
        "third-party analyses are leads: they are listed when they add context, never as the only basis of a "
        "status. Links to sources leave this site.</p>\n"
        "<p>Each section opens on its own. A link to one source opens the section that holds it.</p>\n"
        # A bar of jump links, not prose: a <nav> like the lessons' pager, so the paragraph limit does not apply
        f'<nav class="sections" aria-label="Sections">Sections: {sections}</nav>'
    )


def _section(file_name: str, ref_ids: list[str], site: Site, citing_pages: dict, ctx: PageContext) -> str:
    """One reference file's sources, folded closed (pq-plan73#D27).

    The fold itself carries `section-<file>`, so the "Sections:" bar still reaches it and the script opens it; each
    entry keeps its own `ref-<id>`, so a reference link from any page lands on its entry inside the open fold.
    """
    title = SECTION_TITLES.get(file_name, file_name)
    prefix = REFERENCE_PREFIXES.get(file_name, "")
    items = "\n".join(_reference_item(ref_id, site.refs[ref_id], citing_pages.get(ref_id, []), ctx) for ref_id in ref_ids)
    prefix_note = f' <span class="ref-id">({esc(prefix)}-…, {len(ref_ids)})</span>' if prefix else ""
    listing = f"<ul>\n{items}\n</ul>" if ref_ids else '<p class="muted">No references yet.</p>'
    return (
        f'<details class="references ref-section" id="section-{esc(file_name)}">\n'
        f"<summary><h2>{esc(title)}{prefix_note}</h2></summary>\n{listing}\n</details>"
    )


def _reference_item(ref_id: str, ref: dict, cited_on: list[tuple[str, str]], ctx: PageContext) -> str:
    # The source's own date and the day it was read are dates the build writes, so both take the one format
    # (pq-plan73#D28, #D44), as the page reference lists of `base._ref_item` do.
    parts = [external_link(ref.get("url", ""), esc(ref.get("title") or ref_id))]
    if ref.get("publisher"):
        parts.append(esc(ref["publisher"]))
    dated = date_or_undated(ref)
    if dated:
        parts.append(dated)
    kind = ref.get("kind", "")
    if kind:
        parts.append(f'<span class="kind kind-{esc(kind)}">{esc(REFERENCE_KIND_LABELS.get(kind, kind))}</span>')
    if ref.get("accessed"):
        parts.append(f"accessed {time_tag(ref['accessed'])}")
    also = also_links(ref)
    if cited_on:
        links = ", ".join(
            f'<a href="{esc(ctx.link(path))}#ref-{esc(ref_id)}">{title}</a>' for path, title in cited_on
        )
        cited = f'<br><span class="cited-on">Cited on: {links}</span>'
    else:
        cited = '<br><span class="cited-on muted">Not cited on any page yet.</span>'
    return f'<li id="ref-{esc(ref_id)}"><span class="ref-id">{esc(ref_id)}</span> {", ".join(parts)}{also}{cited}</li>'
