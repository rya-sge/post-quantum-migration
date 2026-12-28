"""The shared layout and the inline pieces every page uses: escaping, reference markers, "?" help, badges.

Every page goes through `page()`, which fills `templates/base.html` (header, nav, footer, CSP).
Text from the data goes through `text()`: escaped first, then its `[[std:id]]`, `[[REF]]` and `{{term}}`
markers are turned into markup (plan pq-roadmap-site §3.6, pq-roadmap-site#D6, #D7, #D17; pq-roadmap-site-v2#D7).
"""

from __future__ import annotations

import html
import re
import string
from dataclasses import dataclass
from datetime import date
from functools import cache
from pathlib import Path
from urllib.parse import urlsplit

from ..sitedata import (
    CATEGORY_SECTIONS, CATEGORY_TITLES, CHAIN_PAGES, FIG_MARKER, LEGEND, LEVEL_BANDS, MENU_PAGES_IN_SECTIONS,
    REF_MARKER, STD_MARKER, TERM_MARKER, Site, asks_for_title, plain_join, section_of,
)
from .level_textures import texture_key_defs, texture_key_swatch

SITE_NAME = "Post-quantum migration tracker"  # pq-roadmap-site-v2#D13
SITE_SUBTITLE = "Blockchains, wallets, custody and infrastructure: what each project has published"
LOGO_LINK = "https://rya-sge.github.io/access-denied/"  # the author's blog, credited on About (#D20); the header logo links home (#D186)
CONTACT_URL = "https://x.com/ADCDIII"  # the contact note (#D15)
TEMPLATE_PATH = Path(__file__).resolve().parents[2] / "templates" / "base.html"

AUTHOR_LINKS = (
    ("https://x.com/ADCDIII", "X: @ADCDIII"),
    ("https://www.linkedin.com/in/ryan-sge", "LinkedIn: ryan-sge"),
    ("https://github.com/rya-sge", "GitHub"),  # the profile, not the repository (person's request, 2026-12-11)
)

# Every status page in order: the categories as CATEGORY_TITLES lists them, then Guidance and Timeline. The header
# shows the categories in the section tabs and the last two as links of their own (pq-plan73#D59, #D60).
STATUS_NAV = tuple((f"{category_id}.html", title) for category_id, title in CATEGORY_TITLES.items()) + (
    ("guidance.html", "Guidance"),
    ("timeline.html", "Timeline"),
)
STATUS_LINKS_OUTSIDE_SECTIONS = tuple(
    (target, label) for target, label in STATUS_NAV if target.removesuffix(".html") not in CATEGORY_TITLES
)

REFERENCE_KIND_LABELS = {
    "official": "official",
    "media": "media",
    "x": "on X",
    "paper": "paper",
    "code": "code",
    "third-party": "third party",
}


class PageContext:
    """What one page being rendered needs to remember: where it sits, what it cited, its popover ids."""

    def __init__(self, path: str) -> None:
        self.path = path
        self.depth = path.count("/")
        self.cited: list[str] = []
        self._popover_count = 0

    @property
    def root(self) -> str:
        return "../" * self.depth

    def link(self, target: str) -> str:
        """A link from this page to an output path given from the site root."""
        return self.root + target

    def cite(self, ref_id: str) -> int:
        if ref_id not in self.cited:
            self.cited.append(ref_id)
        return self.cited.index(ref_id) + 1

    def next_popover_id(self, term_id: str) -> str:
        self._popover_count += 1
        return f"t-{term_id}-{self._popover_count}"


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def table_scroll(label: str) -> str:
    """Open the sideways-scroll wrapper of a table as a named region a keyboard can reach and scroll."""
    return f'<div class="table-scroll" tabindex="0" role="region" aria-label="{esc(label)}">'


def is_web_url(url: object) -> bool:
    return isinstance(url, str) and urlsplit(url).scheme in ("http", "https")


NEW_TAB_MARK = '<span class="new-tab" aria-hidden="true">↗</span><span class="visually-hidden"> (opens in a new tab)</span>'


def external_link(url: str, label_html: str) -> str:
    """A link to another host, in a new tab, sending no referrer (pq-roadmap-site-v2#D6); a non-web URL stays text."""
    if not is_web_url(url):
        return label_html
    return f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{label_html}{NEW_TAB_MARK}</a>'


def human_date(iso: str) -> str:
    """The site's one date format, for every date the build writes (pq-plan73#D28, #D44).

    '2026-12-09' -> '9 December 2026', '2026-12' -> 'December 2026', '2026' -> '2026'. A date the build does not
    write is untouched: dates inside the data's own prose ("9 Dec 2026") stay as written, and the standards strip
    keeps its short labels (log D192, `charts._shown_date`). Anything else is shown as given."""
    if isinstance(iso, str) and re.fullmatch(r"\d{4}", iso):
        return esc(iso)
    if isinstance(iso, str) and re.fullmatch(r"\d{4}-\d{2}", iso):
        month = date(int(iso[:4]), int(iso[5:7]), 1)
        return f"{month.strftime('%B')} {month.year}"
    try:
        parsed = date.fromisoformat(iso)
    except (TypeError, ValueError):
        return esc(iso)
    return f"{parsed.day} {parsed.strftime('%B')} {parsed.year}"


def time_tag(iso: str) -> str:
    """A date as a `<time>`, in the one format; a year and a month are valid `datetime` values of their own."""
    return f'<time datetime="{esc(iso)}">{human_date(iso)}</time>' if iso else ""


# A source's URL pinned at a full commit: the version is fixed, so the source is not undated (D259).
PINNED_AT_A_COMMIT = re.compile(r"/(?:blob|tree|raw|commit|blame)/[0-9a-f]{40}(?:[/?#]|$)")
UNDATED_WORD = '<span class="undated">undated</span>'


def date_or_undated(ref: dict) -> str:
    """A reference's publication date, or the word saying it has none; empty when neither applies (D259).

    A documentation page, a repository or an undated FAQ publishes no date of its own, and leaving the field
    empty rendered nothing at all, so a reader could not tell "this source carries no date" from "nobody wrote
    one down". The word stands where the date would, so it answers the same question.

    A URL pinned at a commit is not undated: the commit fixes which version was read, which the project's own
    source rule ranks above an access date, and several such titles already name the commit themselves.
    """
    if ref.get("date"):
        return time_tag(ref["date"])
    if PINNED_AT_A_COMMIT.search(ref.get("url") or ""):
        return ""
    return UNDATED_WORD


# --- markers ---------------------------------------------------------------------------------


def text(s: str, site: Site, ctx: PageContext) -> str:
    """Escape a data string, then render its markers."""
    return markers(esc(s or ""), site, ctx)


def markers(safe_html: str, site: Site, ctx: PageContext) -> str:
    """Render the `[[std:id]]`, `[[REF]]` and `{{term}}` / `{{term|label}}` markers inside HTML that is already safe."""
    with_refs = REF_MARKER.sub(lambda match: ref_marker(match.group(1), site, ctx), standard_links(safe_html, site))
    return TERM_MARKER.sub(lambda match: term_help(match.group(1), match.group(2), site, ctx), with_refs)


def standard_links(safe_html: str, site: Site) -> str:
    """Each `[[std:id]]` as a new-tab link to the standard's official page; it is never a reference (#D7).

    `[[std:id|title]]` carries the document's own title after its number (#D237)."""
    return STD_MARKER.sub(lambda match: standard_link(match.group(1), site, asks_for_title(match.group(0))), safe_html)


def standard_link(std_id: str, site: Site, with_title: bool = False) -> str:
    """One standard as a link to its official page: its number, and with `with_title` its own title in quotes.

    The quotation marks say the words are the document's title, verbatim, and never the site's paraphrase (#D237);
    the whole citation is one link, so the new-tab mark lands at its end instead of inside the phrase."""
    standard = site.standards.get(std_id)
    if standard is None:
        return f'<span class="ref-missing">[{esc(std_id)}?]</span>'
    label = esc(standard.get("name", std_id))
    title = str(standard.get("title") or "")
    if with_title and title:
        label = f'{label} <span class="std-title">&ldquo;{esc(title)}&rdquo;</span>'
    return external_link(standard.get("url", ""), label)


def text_with_refs(item: dict, site: Site, ctx: PageContext) -> str:
    """An item's `text` with markers, followed by a marker for each of its `refs` not already inline."""
    item_text = item.get("text", "")
    inline = set(REF_MARKER.findall(item_text))
    trailing = "".join(ref_marker(ref_id, site, ctx) for ref_id in item.get("refs", []) if ref_id not in inline)
    return text(item_text, site, ctx) + trailing


def prose(
    value: str | list, site: Site, ctx: PageContext, refs: list[str] | tuple[str, ...] = (), css: str = "",
    first_css: str = "", prefix: str = ""
) -> str:
    """A prose field as HTML (pq-roadmap-site-v2#D60): a string is one paragraph; a list holds blocks, each a string
    (a paragraph) or a list of strings (a bulleted list). Each of `refs` not already cited inline is added after the
    last block's text, where a one-paragraph field put it. `css` goes on every block, `first_css` on the first one.

    `prefix` is ready-made HTML that opens the field, for one that reads as a label and then its answer, such as the
    upgrade path's "Keys that never move: " (#D428). It joins the first paragraph rather than standing on its own, so
    that a field split into blocks still opens with the same sentence a one-paragraph field did, and so that the label
    never renders as a paragraph with nothing after it. A field whose first block is a bulleted list has no sentence
    to open, so there the prefix does take a paragraph of its own."""
    blocks = [value] if isinstance(value, str) else list(value or [])
    inline = set(REF_MARKER.findall(plain_join(value)))
    trailing = "".join(ref_marker(ref_id, site, ctx) for ref_id in refs if ref_id not in inline)
    parts = []
    if prefix and blocks and not isinstance(blocks[0], str):
        parts.append(f"<p>{prefix}</p>")
        prefix = ""
    for position, block in enumerate(blocks):
        tail = trailing if position == len(blocks) - 1 else ""
        classes = " ".join(name for name in (css, first_css if position == 0 else "") if name)
        if isinstance(block, str):
            attribute = f' class="{esc(classes)}"' if classes else ""
            opener = prefix if position == 0 else ""
            parts.append(f"<p{attribute}>{opener}{text(block, site, ctx)}{tail}</p>")
        else:
            items = [text(item, site, ctx) for item in block]
            if items and tail:
                items[-1] += tail
            list_classes = " ".join(name for name in ("prose-list", css) if name)
            parts.append(f'<ul class="{esc(list_classes)}">' + "".join(f"<li>{item}</li>" for item in items) + "</ul>")
    return "\n".join(parts)



def item_html(item: dict, site: Site, ctx: PageContext) -> str:
    """A gap or takeaway (an item with `text` and `refs`) as the HTML inside its `<li>`. A string `text` stays one
    run of text, as before; a prose list (pq-guidance-bridges#D57) becomes a lead paragraph and bulleted lists, with
    the refs not cited inline after the last block."""
    item_text = item.get("text", "")
    if isinstance(item_text, str):
        return text_with_refs(item, site, ctx)
    return prose(item_text, site, ctx, refs=item.get("refs", []))

def ref_marker(ref_id: str, site: Site, ctx: PageContext) -> str:
    ref_id = ref_id.strip()
    if ref_id not in site.refs:
        return f'<span class="ref-missing">[{esc(ref_id)}?]</span>'
    number = ctx.cite(ref_id)
    return f'<sup class="ref"><a href="#ref-{esc(ref_id)}" aria-label="Reference {number}">[{number}]</a></sup>'


def term_help(term_id: str, label: str | None, site: Site, ctx: PageContext) -> str:
    """The term's words, then a "?" button opening a native popover (no JS); a link where popover is unsupported."""
    term = site.terms.get(term_id)
    if term is None:
        return esc(label or term_id)
    name = esc(term.get("term", term_id))
    shown = label if label is not None else name  # label arrives already escaped
    popover_id = ctx.next_popover_id(term_id)
    more_href = esc(ctx.link(f"terms.html#{term_id}"))
    return (
        f'<span class="term">{shown}'
        f'<button type="button" class="help" popovertarget="{popover_id}" aria-label="What is {name}?">?</button>'
        f'<a class="help-link" href="{more_href}" aria-label="What is {name}?">?</a>'
        f'<span popover id="{popover_id}" class="help-pop"><strong>{name}</strong>: {standard_links(esc(term.get("short", "")), site)} '
        f'<a href="{more_href}">More on {name}</a></span></span>'  # a link text that says where it goes (D28)
    )


HTML_TAG = re.compile(r"<[^>]+>")


def _standard_in_words(match: re.Match, site: Site) -> str:
    """A standard marker as the words the page shows: its number, and its quoted title when the marker asks for
    one (#D237), so the search index holds no word the reader cannot see (#M6)."""
    standard = site.standards.get(match.group(1), {})
    name = standard.get("name", match.group(1))
    title = str(standard.get("title") or "")
    return f'{name} "{title}"' if asks_for_title(match.group(0)) and title else name


def plain_text(s: str, site: Site) -> str:
    """A data string (or a prose list, its blocks joined) as plain words: standards by name and, where the marker
    asks for it, the standard's own title, terms by label, references dropped, spaces collapsed."""
    with_standards = STD_MARKER.sub(lambda match: _standard_in_words(match, site), plain_join(s or ""))
    without_refs = REF_MARKER.sub("", with_standards)
    with_terms = TERM_MARKER.sub(
        lambda match: match.group(2) if match.group(2) is not None else site.terms.get(match.group(1), {}).get("term", match.group(1)),
        without_refs,
    )
    return " ".join(with_terms.split())


def html_plain_text(fragment: str, site: Site) -> str:
    """An HTML fragment (a lesson) as plain words, its tags stripped and its markers resolved."""
    return plain_text(html.unescape(HTML_TAG.sub(" ", FIG_MARKER.sub(" ", fragment))), site)


def contact_note(ctx: PageContext) -> str:
    """"Something missing or wrong?" with the X link (pq-roadmap-site-v2#D15); a plain link, no form."""
    return f'<p class="contact-note">Something missing or wrong? Tell me on X: {external_link(CONTACT_URL, "@ADCDIII")}</p>'


def ref_list(site: Site, ctx: PageContext) -> str:
    """This page's reference list, in the order of first citation; empty when the page cites nothing."""
    if not ctx.cited:
        return ""
    items = "\n".join(_ref_item(ref_id, site.refs[ref_id]) for ref_id in ctx.cited)
    # The sources stay open. The draft folded them, and the maintainer refused it: on a site whose argument is that
    # its figures are traceable, the evidence does not go behind a click, and the source list is what tells this
    # tracker apart from the aggregators it will not copy from (log D399, refused 2026-12-25).
    return (f'<section class="references" id="references">\n<h2>References</h2>\n'
            f'<ol>\n{items}\n</ol>\n</section>')


def _ref_item(ref_id: str, ref: dict) -> str:
    # A reference's own date and the day it was read are dates the build writes, so they read in the one format and
    # carry their machine value (pq-plan73#D28, #D44); both may be a year or a month alone.
    parts = [external_link(ref.get("url", ""), esc(ref.get("title", ref_id)))]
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
    return f'<li id="ref-{esc(ref_id)}">{", ".join(parts)}{also} <span class="ref-id">{esc(ref_id)}</span></li>'


def also_links(ref: dict) -> str:
    """A reference's other copies, after its main link: ". Also: DOI ↗ · HAL ↗" (empty when it has none)."""
    items = [item for item in ref.get("also") or [] if isinstance(item, dict) and item.get("url")]
    if not items:
        return ""
    links = " · ".join(external_link(item["url"], esc(item.get("label", ""))) for item in items)
    return f'. <span class="also">Also: {links}</span>'


def status_badge(level: str, texture_key: bool = False) -> str:
    """The level as a badge: its shape and its word beside the colour, so colour is never the only cue (log D92).

    `texture_key=True` puts the texture the level's chart bars carry inside the badge, which is how the legend
    identifies the levels of every chart on the page (log D210). Elsewhere a badge keeps the shape and the word."""
    entry = LEGEND.get(level)
    if entry is None:
        return f'<span class="status">{esc(level)}</span>'
    return (
        f'<span class="status status-{esc(level)}" title="{esc(entry.meaning)}">'
        f'{texture_key_swatch(level) if texture_key else ""}'
        f'<span class="shape" aria-hidden="true">{entry.shape}</span> {esc(entry.word)}</span>'
    )


def in_use_levels_note() -> str:
    """The sentence beside the legend that tells the two levels readers confuse apart (pq-plan73#D31, R5).

    Both words come from `LEGEND`, so the note cannot drift from the level definitions; no new criterion is stated."""
    announced, in_use = LEGEND["live"], LEGEND["production"]
    return (
        f'<p class="legend-note">The two that are easiest to confuse: <strong>{esc(in_use.word)}</strong> is '
        f'{esc(in_use.meaning)}, while <strong>{esc(announced.word)}</strong> is {esc(announced.meaning)}.</p>'
    )


def legend_line(ctx: PageContext, provider: bool = False) -> str:
    """The legend, a link to the note that levels can be hard to tell apart and, on a provider category
    (`"provider": true` in its JSON), the note that levels and placement may differ from the provider's own view.

    It is also the key to the page's charts: each level carries the texture its bars are drawn with, so one key
    serves the table and every chart (log D210). `charts.py` draws from the same tiles, in `level_textures`."""
    # The nine levels in four colour bands, each level keeping its shape and word (pq-readability-hw-staking#D6).
    bands = "".join(
        f'<li class="band band-{esc(band.band_id)}"><span class="band-name">{esc(band.name)}:</span> '
        + " ".join(status_badge(level, texture_key=True) for level in band.levels) + "</li>"
        for band in LEVEL_BANDS
    )
    line = (
        f'<div class="legend">{texture_key_defs()}<p class="legend-title">Legend, in four colour bands:</p>'
        f'<ul class="legend-bands">{bands}</ul>'
        f'<p class="legend-note">Each level shows the texture its bars carry in this page\'s charts.</p>'
        f"{in_use_levels_note()}"
        f'<p class="legend-links"><a href="{ctx.link("about.html#legend")}">What they mean</a>. '
        f'Levels can be hard to tell apart: <a href="{ctx.link("about.html#levels-note")}">see About</a>.</p></div>'
    )
    if provider:
        line += (
            '\n<p class="provider-note">Levels and placement are assigned from each provider\'s published material; '
            "providers may classify themselves differently. Corrections with a source are welcome "
            f'(<a href="{ctx.link("about.html#providers-note")}">About, providers</a>).</p>'
        )
    return line


def coming_soon(what: str) -> str:
    return f'<p class="notice">{esc(what)} is being written (coming in phase 2).</p>'


def canonical_url(ctx: PageContext) -> str:
    """This page's one public URL, for `<link rel="canonical">` and `og:url` (pq-plan73#D29, #D30).

    `render/sitemap.py` holds `SITE_URL`, the single place the site's address is written; it is imported here when
    called, not at the top, because it imports `node_upgrades`, which imports this module."""
    from .sitemap import page_url

    return page_url(ctx.path)


# --- "On this page" (pq-plan73#D82) ----------------------------------------------------------
#
# The long pages, where a reader scrolls past several sections before finding the one they came for. The list is a
# closed fold written here, from the page's own `<h2>` headings: no page module and no script are involved, and
# the Docker test (menu-library-test.md §6) measured this against Tocbot and kept it. Main sections only — on a
# page whose status table already indexes the entries, the table is the index of those.

PAGES_WITH_CONTENTS = frozenset({
    "references.html", "chains.html", "bridges.html", "timeline.html", "gaps.html", "custody.html", "about.html",
    # D258: nine sections, and a reader who came for the address table should not scroll the rules and the figures
    # to reach it.
    "bitcoin-exposure.html",
# D381: a dedicated chain page gathers everything the site holds about one chain, so it is long by design and a
# reader who came for the upgrade path should not scroll the schemes to find it.
}) | frozenset(CHAIN_PAGES.values())
LEAST_SECTIONS_FOR_CONTENTS = 3  # two headings are not a contents list
# A heading, with the `<section id>` wrapping it when it has one: that id is the anchor the reader already has.
CONTENTS_HEADING = re.compile(
    r'(?P<section><section\b[^>]*\bid="(?P<section_id>[^"]+)"[^>]*>\s*)?<h2(?P<attributes>[^>]*)>(?P<inner>.*?)</h2>',
    re.S,
)
HEADING_ID = re.compile(r'\bid="([^"]*)"')
ANY_ID = re.compile(r'\bid="([^"]+)"')
NOT_IN_A_SLUG = re.compile(r"[^a-z0-9]+")


def heading_words(inner_html: str) -> str:
    """A heading's words, its markup dropped and its entities read back, for the contents list's link text."""
    return " ".join(html.unescape(HTML_TAG.sub(" ", inner_html)).split())


def _free_id(wanted: str, taken: set[str]) -> str:
    """`wanted`, or `wanted-2`, `wanted-3`… when the page already uses it."""
    slug = NOT_IN_A_SLUG.sub("-", wanted.lower()).strip("-") or "section"
    if slug not in taken:
        return slug
    return next(f"{slug}-{n}" for n in range(2, len(taken) + 3) if f"{slug}-{n}" not in taken)


def contents_list(body: str, ctx: PageContext, site: Site) -> str:
    """`body` with an "On this page" fold before it, and an id on every heading the fold links that lacked one.

    A heading keeps its own id where it has one, and takes its `<section>`'s where that has one, so every anchor
    the site already publishes keeps working and no link in the list is new to the page."""
    if ctx.path not in PAGES_WITH_CONTENTS:
        return body
    taken = set(ANY_ID.findall(body)) | _ids_the_template_writes(site)
    entries: list[tuple[str, str]] = []

    def anchored(match: re.Match) -> str:
        attributes, inner = match.group("attributes"), match.group("inner")
        own = HEADING_ID.search(attributes)
        heading_id = own.group(1) if own else match.group("section_id") or _free_id(heading_words(inner), taken)
        taken.add(heading_id)
        entries.append((heading_id, heading_words(inner)))
        if own or match.group("section_id"):
            return match.group(0)
        return f'{match.group("section") or ""}<h2 id="{esc(heading_id)}"{attributes}>{inner}</h2>'

    with_anchors = CONTENTS_HEADING.sub(anchored, body)
    if len(entries) < LEAST_SECTIONS_FOR_CONTENTS:
        return body
    items = "".join(f'<li><a href="#{esc(anchor)}">{esc(words)}</a></li>' for anchor, words in entries)
    return (
        f'<details class="page-toc"><summary>On this page</summary><ol>{items}</ol></details>\n{with_anchors}'
    )


def _ids_the_template_writes(site: Site) -> set[str]:
    """The ids that live outside a page's body, so a heading never takes one of them: the theme control
    (pq-plan74#D212), the header's search field and its input (pq-plan74#D228), the phone drawer, the panels the
    tabs open, and the heading of every column inside them (pq-plan74#D217)."""
    menus = [categories_menu(site), LEARN_MENU, ABOUT_MENU]
    return (
        {"main", PHONE_DRAWER_ID, THEME_SELECT_ID, HEADER_SEARCH_ID, HEADER_SEARCH_INPUT_ID}
        | {f"nav-{menu.menu_id}" for menu in menus}
        | {column_heading_id(column.column_id) for menu in menus for column in menu.columns}
    )


# --- layout ----------------------------------------------------------------------------------


@cache
def _template() -> string.Template:
    return string.Template(TEMPLATE_PATH.read_text(encoding="utf-8"))


# --- the header navigation (pq-plan73#D59-D62, #D82, #D83; pq-plan74#D207, #D217) -------------
#
# One bar: Status, the Categories tab, Guidance and Timeline, the Learn and About menus, Search. Categories opens
# one panel of five columns, one per section of CATEGORY_SECTIONS (pq-plan74#D217, which folded the five section
# tabs of pq-plan73#D59 into it).
# Every tab is a button that opens its panel as a native popover, the primitive the "?" help already uses
# (pq-plan74#D207). The browser alone opens one panel, closes the others, closes on Escape and on a click outside,
# and keeps the panel in the top layer, so an open panel floats over the page instead of pushing it down.


@dataclass(frozen=True)
class HeaderMenuLink:
    """One link inside a header menu's panel, with the line shown under it (outside the link, pq-plan73#D82)."""

    target: str  # output path, from the site root
    label: str
    nav_line: str = ""  # the category's hand-written one-liner; the Learn and About pages have none


@dataclass(frozen=True)
class HeaderMenuColumn:
    """One column of a panel: the links under one heading. A panel of several columns is the Categories mega menu
    (pq-plan74#D217); the Learn and About panels hold one column and write no heading."""

    column_id: str
    heading: str
    links: tuple[HeaderMenuLink, ...]


@dataclass(frozen=True)
class HeaderMenu:
    """One tab of the header bar: the word on its button, the columns its panel lists, and the row under them."""

    menu_id: str
    tab_label: str
    columns: tuple[HeaderMenuColumn, ...]
    # The row across the foot of the panel, under the columns and separated from them: the Categories panel's way
    # out to the whole table (pq-plan74#D233). The Learn and About panels have none, because there is no page that
    # is all of what they list.
    all_link: HeaderMenuLink | None = None

    @property
    def links(self) -> tuple[HeaderMenuLink, ...]:
        """Every link the panel holds, in reading order, whatever column it sits in, the foot row last."""
        in_columns = tuple(link for column in self.columns for link in column.links)
        return in_columns + ((self.all_link,) if self.all_link else ())


def _one_column(menu_id: str, links: tuple[HeaderMenuLink, ...]) -> tuple[HeaderMenuColumn, ...]:
    """A panel that is a plain list: one column, no heading, because its tab is already that heading."""
    return (HeaderMenuColumn(menu_id, "", links),)


# The pages that track nothing, in two menus (pq-plan73#D60); every URL is unchanged.
LEARN_MENU = HeaderMenu("learn", "Learn", _one_column("learn", (
    HeaderMenuLink("learn/index.html", "Lessons"),
    HeaderMenuLink("quantum.html", "Quantum computers"),  # pq-roadmap-site-v3#D34
    HeaderMenuLink("algorithms/index.html", "Algorithms"),
    HeaderMenuLink("terms.html", "Glossary"),  # the glossary keeps its URL (pq-readability-nav#D25)
)))
ABOUT_MENU = HeaderMenu("about", "About", _one_column("about", (
    HeaderMenuLink("gaps.html", "Gaps"),
    HeaderMenuLink("references.html", "References"),
    HeaderMenuLink("about.html", "About"),
    # D325: beside About, because it is about the site itself; before the licence and privacy pair, which the
    # footer also links and which a reader looks for together at the end of the list.
    HeaderMenuLink("changelog.html", "Changelog"),
    # D459: the downloads beside the changelog, both for a reader who reuses or follows the data.
    HeaderMenuLink("data.html", "Data"),
    HeaderMenuLink("terms-of-use.html", "Terms of use"),  # pq-readability-nav#D4
    HeaderMenuLink("privacy.html", "Privacy policy"),  # pq-plan73#D49
)))
# The links that stand on their own in the bar, the first and the last of it.
STATUS_PAGE_LINK = ("index.html", "Status")
SEARCH_PAGE_LINK = ("search.html", "Search")
CATEGORIES_MENU_LABEL = "Categories"  # the one tab the five sections fold into (pq-plan74#D217)
# The row across the foot of the Categories panel (pq-plan74#D233), at the maintainer's request. It goes to the
# home page's status table, where every category is listed with where it stands. The anchor is named here and read
# by `render/home.py`, which writes it onto that table's heading, so the link and its target cannot drift; the
# dependency runs that way because `home` already imports this module and the reverse would be a cycle.
# The words name the destination rather than saying "all categories" alone, because the page shows each category's
# status and not a bare list (#D28). Nothing linked into that heading before, so no published address changes.
HOME_CATEGORIES_ANCHOR = "categories"
ALL_CATEGORIES_LINK = HeaderMenuLink(f"index.html#{HOME_CATEGORIES_ANCHOR}", "All categories, and where each one stands")
PHONE_MENU_LABEL = "Menu"  # the one disclosure the whole bar folds into below the phone breakpoint (pq-plan73#D61)
PHONE_DRAWER_ID = "site-menu"  # what the "Menu" button's `popovertarget` names (log D212, pq-plan74#D-74-12)
PHONE_DRAWER_CLOSE_LABEL = "Close the menu"
SEARCH_ITEM_CLASS = "nav-item-search"  # the bar's own Search link, which the drawer head replaces on a phone

# The theme control, rendered here rather than built by `theme.js` (log D212). Built by the script it landed after
# the page was first drawn, which moved everything below it once; rendered here it is laid out with the rest and
# nothing moves. `theme.js` runs in <head> without defer, so it marks the page before that first paint and the
# stylesheet reveals the control only on a marked page: with no JavaScript the control never appears, rather than
# appearing and doing nothing.
THEME_SELECT_ID = "theme-select"
THEME_LABEL = "Theme"
THEME_CHOICES = (("auto", "Auto (system)"), ("light", "Light"), ("dark", "Dark"))

# --- the header's search field (pq-plan74#D228, #D229) ----------------------------------------
#
# The field the reader types in without opening anything, on every page. It writes no request: Enter sends the
# browser to the Search page with the words in the fragment (`search.html#q=canton`), which `site.js` already reads
# there. A `<form>` would need `form-action 'self'` in the policy and would put the words in a request the host
# logs, which the Privacy page promises it never receives (#D229).
#
# It is rendered here and revealed by the stylesheet only on a page `theme.js` has marked, the pattern log D212
# brought in for the theme control: with no JavaScript the field never appears, rather than appearing and doing
# nothing, and the bar's own Search link is what shows instead.
HEADER_SEARCH_ID = "header-search"  # the popover the phone's icon opens, and the field's box at every width
HEADER_SEARCH_INPUT_ID = "header-search-input"
HEADER_SEARCH_LABEL = "Search the site"
HEADER_SEARCH_PLACEHOLDER = "Search chains, wallets, terms…"
HEADER_SEARCH_TAB_LABEL = "Search"  # the phone icon's accessible name; the icon sits one row above "Menu"
HEADER_SEARCH_SHORTCUT = "/"  # the key that puts the cursor in the field (#D230)
# The magnifier, drawn rather than written: a character would be one more thing for a screen reader to read out,
# and the button carries its name in `aria-label` instead.
HEADER_SEARCH_ICON = (
    '<svg class="search-icon" viewBox="0 0 16 16" width="16" height="16" aria-hidden="true" focusable="false">'
    '<circle cx="6.75" cy="6.75" r="4.5" fill="none" stroke="currentColor" stroke-width="1.8"></circle>'
    '<path d="M10.2 10.2 L14 14" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"></path>'
    "</svg>"
)


def header_search(ctx: PageContext) -> str:
    """The search icon and the search field, the last items of the header's brand line.

    Both sit in the brand line and not in the bar below it, because the bar is the "Menu" button and the drawer it
    opens and nothing else: that pairing is the drawer's own structure (`tests/test_header_nav_73.py` reads the two
    as one piece), and a third control between them would be a third thing in the pairing. At the brand line's right
    edge the icon is where a phone reader's thumb already is, one row above "Menu".

    The Search page's address is carried on the input, not written in the script: a page one folder down
    (`algorithms/`, `learn/`) reaches the Search page by a different relative address, and the script is one file
    for every page.

    From the phone breakpoint up the stylesheet hides the icon and lays the field out here in the flow; below it the
    field is a popover the icon opens across the width of the screen. One field, one input, at every width."""
    return (
        f'<button type="button" class="nav-search-tab" popovertarget="{HEADER_SEARCH_ID}"'
        f' aria-label="{esc(HEADER_SEARCH_TAB_LABEL)}">{HEADER_SEARCH_ICON}</button>'
        + _search_field(ctx)
    )


def _search_field(ctx: PageContext) -> str:
    """The field itself: one input, one id, in the header of every page."""
    search_page = esc(ctx.link(SEARCH_PAGE_LINK[0]))
    return (
        f'<div class="header-search" role="search" popover id="{HEADER_SEARCH_ID}">'
        f'<label class="visually-hidden" for="{HEADER_SEARCH_INPUT_ID}">{esc(HEADER_SEARCH_LABEL)}</label>'
        f'<input class="header-search-input" id="{HEADER_SEARCH_INPUT_ID}" type="search"'
        f' placeholder="{esc(HEADER_SEARCH_PLACEHOLDER)}" autocomplete="off" enterkeyhint="search"'
        f' data-search-page="{search_page}">'
        "</div>"
    )


def category_columns(site: Site) -> list[HeaderMenuColumn]:
    """One column per section of CATEGORY_SECTIONS, in order: that section's categories with their `nav_line`, each
    followed by the pages MENU_PAGES_IN_SECTIONS lists after it. Networks therefore reads Blockchains, Bitcoin
    layers, Node upgrades (pq-plan73#D83, which keeps D117's slot for Bitcoin layers).

    These were five tabs of their own until pq-plan74#D217 made them the five columns of one panel."""
    columns = []
    for section_id, section_title, categories in CATEGORY_SECTIONS:
        links: list[HeaderMenuLink] = []
        for category_id in categories:
            category = site.categories.get(category_id) or {}
            links.append(HeaderMenuLink(f"{category_id}.html", CATEGORY_TITLES[category_id], category.get("nav_line", "")))
            links += [
                HeaderMenuLink(menu_page.page_path, menu_page.label, menu_page.nav_line)
                for menu_page in MENU_PAGES_IN_SECTIONS
                if menu_page.section_id == section_id and menu_page.after_category == category_id
            ]
        columns.append(HeaderMenuColumn(section_id, section_title, tuple(links)))
    return columns


def categories_menu(site: Site) -> HeaderMenu:
    """The one Categories tab, the five columns behind it (pq-plan74#D217) and the row out to all of them (#D233)."""
    return HeaderMenu("categories", CATEGORIES_MENU_LABEL, tuple(category_columns(site)), ALL_CATEGORIES_LINK)


def _bar_link(target: str, label: str, ctx: PageContext, item_class: str = "") -> str:
    """A link that sits in the bar itself, not in a menu. `item_class` marks the one the phone drawer replaces."""
    current = ' aria-current="page"' if target == ctx.path else ""
    classes = " ".join(name for name in ("nav-item", item_class) if name)
    return f'<li class="{esc(classes)}"><a href="{ctx.link(target)}"{current}>{esc(label)}</a></li>'


def _menu_tab(menu: HeaderMenu, ctx: PageContext) -> str:
    """A tab and the panel it opens (pq-plan74#D207). The tab is the popover's invoker, which is what gives the
    panel its position and gives the button the `aria-expanded` state, so neither is written here. The tab holding
    the current page carries `aria-current="true"`, its link `"page"`."""
    panel_id = f"nav-{esc(menu.menu_id)}"
    wide = " nav-panel-wide" if len(menu.columns) > 1 else ""
    holds_current = ' aria-current="true"' if any(link.target == ctx.path for link in menu.links) else ""
    columns = "".join(_panel_column(column, ctx) for column in menu.columns)
    return (
        f'<li class="nav-item">'
        f'<button type="button" class="nav-tab" popovertarget="{panel_id}"{holds_current}>{esc(menu.tab_label)}</button>'
        f'<div class="nav-panel{wide}" popover id="{panel_id}">'
        f'<p class="nav-panel-name">{esc(menu.tab_label)}</p>'
        f'<ul class="nav-columns">{columns}</ul>{_panel_foot(menu, ctx)}</div></li>'
    )


def _panel_foot(menu: HeaderMenu, ctx: PageContext) -> str:
    """The row across the foot of a panel, under the columns and outside the list of them (pq-plan74#D233).

    Outside, deliberately: the columns are the panel's choice of category, and this is the way out to all of them
    at once. A sixth column would read as a sixth section, and a row inside one column would belong to that
    section. It is also why this is not an `<li>` of `nav-columns`."""
    if menu.all_link is None:
        return ""
    return (
        f'<p class="nav-panel-all"><a href="{ctx.link(menu.all_link.target)}">{esc(menu.all_link.label)}</a></p>'
    )


def _panel_column(column: HeaderMenuColumn, ctx: PageContext) -> str:
    """One column of a panel. A column with a heading names its own list through `aria-labelledby`, so a reader
    hears "Networks, list" rather than five lists running together; a heading element would sit above the page's
    own `<h1>` and break the heading order, which is why the name is a paragraph."""
    items = "".join(_panel_link(link, ctx) for link in column.links)
    if not column.heading:
        return f'<li class="nav-column"><ul>{items}</ul></li>'
    heading_id = column_heading_id(column.column_id)
    return (
        f'<li class="nav-column"><p class="nav-column-name" id="{heading_id}">{esc(column.heading)}</p>'
        f'<ul aria-labelledby="{heading_id}">{items}</ul></li>'
    )


def column_heading_id(column_id: str) -> str:
    """The id of a column's heading paragraph, which its list points at and no page heading may take."""
    return f"nav-column-{esc(column_id)}"


def _panel_link(link: HeaderMenuLink, ctx: PageContext) -> str:
    """A link in a panel, its description beside it and outside it, so the link's name stays the page's name (#D82)."""
    current = ' aria-current="page"' if link.target == ctx.path else ""
    line = f'<span class="nav-line">{esc(link.nav_line)}</span>' if link.nav_line else ""
    return f'<li><a href="{ctx.link(link.target)}"{current}>{esc(link.label)}</a>{line}</li>'


def _phone_drawer_head(ctx: PageContext) -> str:
    """The first row inside the drawer: Search, then the button that closes it (log D212).

    Search leads the drawer because a reader who opens the menu to look something up should not scroll past every
    section to reach it; the bar's own Search link, last as pq-plan73#D59 placed it, is hidden at that width.
    The close button exists because a drawer that fills the screen leaves no outside to click: without it a reader
    with no keyboard could only leave by following a link."""
    search_target, search_label = SEARCH_PAGE_LINK
    current = ' aria-current="page"' if search_target == ctx.path else ""
    return (
        '<div class="nav-drawer-head">'
        f'<a class="nav-drawer-search" href="{ctx.link(search_target)}"{current}>{esc(search_label)}</a>'
        f'<button type="button" class="nav-close" popovertarget="{PHONE_DRAWER_ID}" popovertargetaction="hide"'
        f' aria-label="{esc(PHONE_DRAWER_CLOSE_LABEL)}">Close</button>'
        "</div>"
    )


def _theme_row() -> str:
    """The theme control as the last row of the menu's list. The `<select>` carries no value here: which one is
    chosen lives in the reader's browser, so `theme.js` sets it; rendering a choice would show "Auto" to someone
    whose stored choice is "Dark" until the script ran."""
    options = "".join(f'<option value="{esc(value)}">{esc(label)}</option>' for value, label in THEME_CHOICES)
    return (
        '<li class="nav-item nav-theme"><div class="theme-switch">'
        f'<label for="{THEME_SELECT_ID}">{esc(THEME_LABEL)}</label>'
        f'<select id="{THEME_SELECT_ID}">{options}</select>'
        "</div></li>"
    )


def header_nav(site: Site, ctx: PageContext) -> str:
    """The whole header bar. Below the phone breakpoint it is a drawer: the "Menu" button opens the popover that
    holds it, over the page (log D212, from pq-plan74#D-74-12, replacing the `<details>` fold of pq-plan73#D61).
    From the breakpoint up the stylesheet lays the same element out in the flow and hides the button.

    The popover is the primitive D93 already brought into this site for the "?" help, so Escape, the click outside
    and the focus returning to the button all come from the browser; `site.js` adds no behaviour for the drawer."""
    items = [_bar_link(*STATUS_PAGE_LINK, ctx)]
    items.append(_menu_tab(categories_menu(site), ctx))
    items += [_bar_link(target, label, ctx) for target, label in STATUS_LINKS_OUTSIDE_SECTIONS]
    items += [_menu_tab(menu, ctx) for menu in (LEARN_MENU, ABOUT_MENU)]
    items.append(_bar_link(*SEARCH_PAGE_LINK, ctx, item_class=SEARCH_ITEM_CLASS))
    items.append(_theme_row())
    return (
        '<nav class="site-nav" aria-label="Site">'
        f'<button type="button" class="nav-fold-tab" popovertarget="{PHONE_DRAWER_ID}">{esc(PHONE_MENU_LABEL)}</button>'
        f'<div popover id="{PHONE_DRAWER_ID}" class="nav-fold">'
        f'{_phone_drawer_head(ctx)}'
        f'<ul class="nav-items">{"".join(items)}</ul>'
        "</div></nav>"
    )


def breadcrumb(ctx: PageContext, category: str) -> str:
    """Status › <section> › <category> on a category page; the section link goes to that section of the home
    page's table (pq-readability-nav#D8)."""
    section_id, section_title = section_of(category)
    return breadcrumb_to(ctx, section_id, section_title, CATEGORY_TITLES[category], f"{category}.html")


def breadcrumb_to(ctx: PageContext, section_id: str, section_title: str, label: str, target: str) -> str:
    """Status › <section> › <label> for a page sitting in a section of the home page's table: the category pages,
    and the Node upgrades page, which is a page in Networks and not a category (pq-plan73#D48)."""
    crumbs = (
        f'<li><a href="{ctx.link("index.html")}">Status</a></li>'
        f'<li><span class="crumb-sep" aria-hidden="true">›</span> '
        f'<a href="{ctx.link(f"index.html#s-{section_id}")}">{esc(section_title)}</a></li>'
        f'<li><span class="crumb-sep" aria-hidden="true">›</span> '
        f'<a href="{ctx.link(target)}" aria-current="page">{esc(label)}</a></li>'
    )
    return f'<nav class="breadcrumb" aria-label="Breadcrumb"><ol>{crumbs}</ol></nav>'


def section_siblings(ctx: PageContext, category: str) -> str:
    """"In this section": links to the other categories of the category's section; empty when it has none."""
    section_id = section_of(category)[0]
    others = next(members for listed_id, _, members in CATEGORY_SECTIONS if listed_id == section_id)
    links = " · ".join(
        f'<a href="{ctx.link(f"{other}.html")}">{esc(CATEGORY_TITLES[other])}</a>' for other in others if other != category
    )
    return f'<p class="section-siblings">In this section: {links}</p>' if links else ""


def _footer(site: Site, ctx: PageContext) -> str:
    snapshot = f"Snapshot: {time_tag(site.snapshot)}." if site.snapshot else "Snapshot: no data yet."
    links = [
        f'<li><a href="{ctx.link("privacy.html")}">Privacy policy</a></li>',  # pq-plan73#D49
        f'<li><a href="{ctx.link("terms-of-use.html")}">Terms of use</a></li>',  # pq-readability-nav#D4
        f'<li><a href="{ctx.link("about.html")}">About</a></li>',
    ]
    links += [f"<li>{external_link(url, esc(label))}</li>" for url, label in AUTHOR_LINKS]
    return (
        f"<p>{snapshot} Each entry shows its own &ldquo;as of&rdquo; date.</p>\n"
        "<p>Prepared with Claude (Anthropic, one of the companies discussed on this site). "
        "Not investment advice. Check the sources: primary sources are preferred, media reports are marked.</p>\n"
        f"{contact_note(ctx)}\n"
        f'<ul class="footer-links">{"".join(links)}</ul>'
    )


def page(title: str, body: str, site: Site, ctx: PageContext, above_title: str = "", feed: Feed | None = None) -> str:
    """A whole HTML page: the layout, nav, footer and CSP meta around `body` (already HTML). `above_title` (HTML)
    goes before the `<h1>`: a category page's breadcrumb and its "In this section" line. `feed` names an Atom feed
    the page announces in its `<head>`, where a feed reader looks for it (D459): the changelog's.

    The `<h1>` is the page's own title. The draft gave the home page a question instead, and the maintainer refused
    it: the site's name tells a first-time visitor they are in the right place and is what a shared link previews,
    and the question reads just as well in the lead paragraph under it (log D423, refused 2026-12-25). The search
    field stays in the header of every page: the draft moved the home page's into the body, and the maintainer
    refused that too (log D396)."""
    # The home page's title is the site name: do not repeat it in the tab title.
    doc_title = title if title == SITE_NAME else f"{title} · {SITE_NAME}"
    return _template().substitute(
        title=esc(title),
        doc_title=esc(doc_title),
        site_name=esc(SITE_NAME),
        site_subtitle=esc(SITE_SUBTITLE),
        root=ctx.root,
        canonical_url=esc(canonical_url(ctx)),
        feed_link=_feed_link(feed, ctx),
        header_search=header_search(ctx),
        site_nav=header_nav(site, ctx),
        above_title=above_title,
        body=contents_list(body, ctx, site),
        footer=_footer(site, ctx),
    )


@dataclass(frozen=True)
class Feed:
    """An Atom feed a page announces: its path from the site root and the title a feed reader lists it under."""

    path: str
    title: str


def _feed_link(feed: Feed | None, ctx: PageContext) -> str:
    """The `<link rel="alternate">` a feed reader finds a page's feed by; nothing for a page with no feed. It loads
    nothing, so the page's policy is unchanged (D459)."""
    if feed is None:
        return ""
    return (f'<link rel="alternate" type="application/atom+xml" title="{esc(feed.title)}" '
            f'href="{esc(ctx.link(feed.path))}">\n')
