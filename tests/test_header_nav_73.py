"""The header navigation: the Categories mega menu, the Learn and About menus, the phone "Menu", `aria-current`,
and every page reachable from the bar.

**This replaces the Categories-menu tests of plan #72** (`test_nav_72.py`, pq-readability-nav#D7). The person removed
that menu in pq-plan73#D59 and the header was rebuilt around five section tabs, so those four tests described a header
that no longer exists. Every promise they made is made again here, against the new bar, with nothing dropped:

- a menu on every page, each category once, under its section, in order -> `HeaderBarTest`, `CategoryColumnsTest`
- the link text is the category's title                                -> `CategoryColumnsTest`
- `aria-current="page"` on the current page's link alone               -> `AriaCurrentTest`, which also checks the
                                                                          tab holding it (new in #D59)
- Guidance and Timeline outside the menu                               -> `HeaderBarTest`

**The five section tabs are one tab now** (pq-plan74#D217): the sections became the five columns of a single
Categories panel. Every promise #73's tests made about a section tab is made here about its column — the same
categories, in the same order, with the same one-line descriptions — so the rename cost no coverage.

**What "operable by keyboard" is tested as.** Each tab is a `<button popovertarget>` and its panel a native popover
(pq-plan74#D207): the browser opens it, closes the others, closes it on Escape and on a click outside, announces its
state, and keeps it in the top layer so the page below does not move. The suite runs no DOM, so this file asserts the
markup contract that makes that behaviour apply — a `<button>` in the tab order, a `popovertarget` naming its own
panel's `id`, no script-only attribute, every panel's links present while nothing is open — and asserts that
`static/site.js` has stopped doing by hand what the primitive now does. It does not drive a browser;
`KeyboardOperationTest` says so per test.

The site is loaded and rendered once per class, with no rank file.
"""

from __future__ import annotations

import html
from html.parser import HTMLParser
import posixpath
import re
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import PAGES
from pqsite.render.base import (
    ABOUT_MENU, ALL_CATEGORIES_LINK, CATEGORIES_MENU_LABEL, HOME_CATEGORIES_ANCHOR, LEARN_MENU, PHONE_DRAWER_ID,
    PHONE_MENU_LABEL, SEARCH_ITEM_CLASS, SEARCH_PAGE_LINK, STATUS_LINKS_OUTSIDE_SECTIONS, STATUS_PAGE_LINK,
    THEME_SELECT_ID, categories_menu, category_columns, column_heading_id,
)
from pqsite.sitedata import CATEGORY_SECTIONS, CATEGORY_TITLES, MENU_PAGES_IN_SECTIONS

ROOT = Path(__file__).resolve().parents[1]
SITE_SCRIPT = ROOT / "static" / "site.js"
THEME_SCRIPT = ROOT / "static" / "theme.js"
STYLESHEET = ROOT / "static" / "style.css"
# pq-plan73#D61: below this width the whole bar is one "Menu" disclosure, above it the summary is hidden. The
# stylesheet writes the two sides as `max-width: 40rem` and `min-width: 40.0625rem` (one device pixel apart).
PHONE_BREAKPOINT_ABOVE = "40.0625rem"

NAV = re.compile(r'<nav class="site-nav" aria-label="Site">(.*?)</nav>', re.S)
# The phone drawer of plan #74 (log D212): a "Menu" button whose `popovertarget` names the popover holding the bar,
# in place of the `<details>` fold pq-plan73#D61 shipped. `head` is the drawer's own first row, Search then Close.
PHONE_DRAWER = re.compile(
    r'<button type="button" class="nav-fold-tab" popovertarget="(?P<target>[^"]*)">(?P<label>[^<]*)</button>'
    r'<div popover id="(?P<drawer_id>[^"]*)" class="nav-fold">'
    r'(?P<head><div class="nav-drawer-head">.*?</div>)'
    r'(?P<inside><ul class="nav-items">.*</ul>)</div>\Z', re.S)
NAV_ITEMS = re.compile(r'<ul class="nav-items">(.*)</ul>\Z', re.S)
# An item's opening tag: "nav-item", and on the bar's own Search link the class that hides it inside the drawer.
BAR_ITEM_START = re.compile(r'<li class="nav-item(?: [^"]*)?">')
THEME_ROW_START = '<div class="theme-switch">'  # the one row of the list that is a control, not a destination
TAPPABLE = frozenset({"a", "button", "summary", "select", "input", "textarea"})
TARGET_HEIGHT = "min-height: 44px"


class _Controls(HTMLParser):
    """Every element inside the drawer a reader can tap, each with the ancestors it sits in.

    The list is read from the built page rather than written down, so a control added to the menu later is checked
    the day it is added -- and a control renamed does not quietly leave a hard-coded selector matching nothing."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, frozenset[str]]] = []
        self.controls: list[list[tuple[str, frozenset[str]]]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        classes = frozenset((dict(attrs).get("class") or "").split())
        self.stack.append((tag, classes))
        if tag in TAPPABLE:
            self.controls.append(list(self.stack))
        if tag in ("input", "br", "img", "hr"):  # void: never closed
            self.stack.pop()

    def handle_endtag(self, tag: str) -> None:
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                del self.stack[index:]
                return


def _selector_matches(selector: str, path: list[tuple[str, frozenset[str]]]) -> bool:
    """Whether a selector matches a control's path. Only the shapes this stylesheet uses: tag and class components
    joined by a space or `>`.

    `>` is read as the parent and a space as any ancestor. Treating them alike is not a harmless simplification:
    it made `.nav-items > .nav-item > a` cover a link deep inside a panel, so shrinking `.nav-panel a` to 32 px
    passed this check. A matcher that is too generous reports nothing wrong with a menu that has a short row."""
    if not selector or ":" in selector or "," in selector:
        return False
    tokens = [token for token in re.split(r"\s*(>)\s*|\s+", selector.strip()) if token]
    parts = [token for token in tokens if token != ">"]
    # joins[i] is True when parts[i] is tied to the part before it by `>`; the first part is tied to nothing
    joins = [index > 0 and tokens[index - 1] == ">"
             for index, token in enumerate(tokens) if token != ">"]

    def fits(part: str, element: tuple[str, frozenset[str]]) -> bool:
        tag = re.match(r"^[a-z]*", part).group(0)
        classes = frozenset(re.findall(r"\.([A-Za-z0-9_-]+)", part))
        return (not tag or tag == element[0]) and classes <= element[1]

    if not fits(parts[-1], path[-1]):  # the last component is the control itself
        return False
    position = len(path) - 1
    for part, is_child in zip(reversed(parts[:-1]), reversed(joins[1:])):
        if is_child:  # `>`: it must be the element directly above
            position -= 1
            if position < 0 or not fits(part, path[position]):
                return False
            continue
        while position > 0:  # a space: any ancestor will do
            position -= 1
            if fits(part, path[position]):
                break
        else:
            return False
    return True
TAB = re.compile(
    r'<button type="button" class="nav-tab" popovertarget="nav-(?P<menu_id>[^"]+)"(?P<tab_attributes>[^>]*)>'
    r'(?P<label>.*?)</button>'
    r'<div class="nav-panel(?P<wide> nav-panel-wide)?" popover id="nav-(?P=menu_id)">'
    r'<p class="nav-panel-name">(?P<panel_name>.*?)</p>'
    # `foot` is the row across the foot of a panel, under the columns and outside the list of them
    # (pq-plan74#D233): the Categories panel's way out to the whole table. Optional, because the Learn and About
    # panels have none. Nothing else here changes: `panel` is still the columns and only the columns, so every
    # assertion this file already made about them reads the same text it read before.
    r'<ul class="nav-columns">(?P<panel>.*)</ul>'
    r'(?P<foot><p class="nav-panel-all"><a href="[^"]*"[^>]*>.*?</a></p>)?</div>\Z', re.S)
# One column of a panel: its heading and the list the heading names. A one-column panel writes neither.
COLUMN = re.compile(
    r'<li class="nav-column">'
    r'(?:<p class="nav-column-name" id="(?P<heading_id>[^"]+)">(?P<heading>.*?)</p>)?'
    r'<ul(?: aria-labelledby="(?P<labelled_by>[^"]+)")?>(?P<links>.*?)</ul></li>', re.S)
BAR_LINK = re.compile(r'<a href="(?P<href>[^"]*)"(?P<attributes>[^>]*)>(?P<label>.*?)</a>\Z', re.S)
PANEL_ITEM = re.compile(
    r'<li><a href="(?P<href>[^"]*)"(?P<attributes>[^>]*)>(?P<label>.*?)</a>'
    r'(?:<span class="nav-line">(?P<nav_line>.*?)</span>)?</li>', re.S)
ANY_LINK = re.compile(r'href="([^"]*)"')
TAGS = re.compile(r"<[^>]+>")
DIGITS = re.compile(r"\d+")
# An attribute a tab must not carry: each one would either take the button out of the tab order, rename the
# control the browser already names, or state an open/closed state the browser does not keep in step. A button
# with `popovertarget` is given `aria-expanded` and the link to its panel by the browser (pq-plan74#D207), so
# writing either here would be a second, stale copy of what the browser maintains.
SCRIPT_ONLY_ON_A_TAB = ("tabindex", "role=", "aria-expanded", "aria-haspopup", "aria-controls", "hidden")


def load_site() -> sitedata.Site:
    return sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")


def render_all(site: sitedata.Site) -> dict[str, str]:
    pages: dict[str, str] = {}
    for render_group in PAGES.values():
        pages.update(render_group(site))
    return pages


def site_path(page_path: str, href: str) -> str:
    """A link as written on `page_path`, as a path from the site root."""
    return posixpath.normpath(posixpath.join(posixpath.dirname(page_path), href))


def words_of(fragment: str) -> str:
    """A fragment's visible words, its markup dropped and its entities read back."""
    return " ".join(html.unescape(TAGS.sub(" ", fragment)).split())


class BarItem:
    """One top-level item of the header bar: a link that sits in the bar, or a tab with its panel."""

    def __init__(self, page_path: str, item_html: str) -> None:
        self.page_path = page_path
        self.html = item_html
        self.tab = TAB.match(item_html)
        self.link = BAR_LINK.match(item_html)
        if (self.tab is None) == (self.link is None):
            raise AssertionError(f"{page_path}: a bar item is neither a link nor a tab: {item_html[:120]!r}")

    @property
    def is_tab(self) -> bool:
        return self.tab is not None

    @property
    def label(self) -> str:
        return words_of((self.tab or self.link).group("label"))

    @property
    def menu_id(self) -> str:
        return self.tab.group("menu_id")

    @property
    def target(self) -> str:
        """Where a bar link goes, as a path from the site root."""
        return site_path(self.page_path, self.link.group("href"))

    @property
    def holds_current(self) -> bool:
        return 'aria-current="true"' in self.tab.group("tab_attributes")

    def columns(self) -> list[dict]:
        """The panel's columns in order: the heading's id and words, what its list says it is named by, and that
        column's links. A one-column panel (Learn, About) has an empty heading and names nothing."""
        panel = self.tab.group("panel")
        found = list(COLUMN.finditer(panel))
        if len(found) != panel.count('<li class="nav-column">'):
            raise AssertionError(f"{self.page_path}: panel {self.menu_id} has a column this test cannot read")
        columns = []
        for column in found:
            items = list(PANEL_ITEM.finditer(column.group("links")))
            if len(items) != column.group("links").count("<li>"):
                raise AssertionError(f"{self.page_path}: panel {self.menu_id} has an item this test cannot read")
            columns.append({
                "heading_id": column.group("heading_id") or "",
                "heading": words_of(column.group("heading") or ""),
                "labelled_by": column.group("labelled_by") or "",
                "links": [{
                    "target": site_path(self.page_path, item.group("href")),
                    "label": words_of(item.group("label")),
                    "nav_line": words_of(item.group("nav_line") or ""),
                    "attributes": item.group("attributes"),
                } for item in items],
            })
        return columns

    def panel_links(self) -> list[dict]:
        """Every link of the tab's panel, in reading order, whatever column it sits in."""
        return [link for column in self.columns() for link in column["links"]]


def header_of(page_path: str, page_html: str) -> str:
    """The one header bar of a page, its `<nav>` wrapper dropped."""
    found = NAV.findall(page_html)
    if len(found) != 1:
        raise AssertionError(f"{page_path}: {len(found)} header bars; expected exactly 1")
    return found[0]


def bar_items(page_path: str, page_html: str) -> list[BarItem]:
    """The bar's top-level items in order. Split on the item class rather than on `</li>`: a panel holds `<li>` of
    its own, so the item ends at the last `</li>` of its chunk."""
    inside = PHONE_DRAWER.match(header_of(page_path, page_html))
    if inside is None:
        raise AssertionError(f"{page_path}: the bar is not one 'Menu' button and one drawer around one list of items")
    items_html = NAV_ITEMS.match(inside.group("inside")).group(1)
    chunks = BAR_ITEM_START.split(items_html)
    if chunks[0]:
        raise AssertionError(f"{page_path}: the item list starts with {chunks[0][:80]!r}, not with an item")
    items = [chunk[: chunk.rindex("</li>")] for chunk in chunks[1:]]
    # The theme control is a row of the same list but is not a place to navigate to, so the bar's own tests do not
    # see it; `test_the_theme_menu_is_in_the_built_html_and_the_script_only_wires_it` is what reads it.
    navigation = [item for item in items if not item.startswith(THEME_ROW_START)]
    if len(navigation) != len(items) - 1:
        raise AssertionError(f"{page_path}: expected exactly one theme row in the list, found {len(items) - len(navigation)}")
    return [BarItem(page_path, item) for item in navigation]


def expected_panel_targets(section_id: str, categories: tuple[str, ...]) -> list[str]:
    """A section tab's links in order: its categories, each followed by the pages listed after it (#D48, #D83)."""
    targets = []
    for category_id in categories:
        targets.append(f"{category_id}.html")
        targets += [menu_page.page_path for menu_page in MENU_PAGES_IN_SECTIONS
                    if menu_page.section_id == section_id and menu_page.after_category == category_id]
    return targets


def expected_bar() -> list[tuple[str, str]]:
    """The bar's items in order, as ("link"|"tab", label): Status, Categories, Guidance and Timeline, Learn,
    About, Search (#D60, pq-plan74#D217)."""
    items = [("link", STATUS_PAGE_LINK[1]), ("tab", CATEGORIES_MENU_LABEL)]
    items += [("link", label) for _, label in STATUS_LINKS_OUTSIDE_SECTIONS]
    items += [("tab", LEARN_MENU.tab_label), ("tab", ABOUT_MENU.tab_label)]
    items.append(("link", SEARCH_PAGE_LINK[1]))
    return items


def every_page_in_the_bar() -> list[str]:
    """Every page the header links directly, in bar order."""
    targets = [STATUS_PAGE_LINK[0]]
    for section_id, _, categories in CATEGORY_SECTIONS:
        targets += expected_panel_targets(section_id, categories)
    targets += [target for target, _ in STATUS_LINKS_OUTSIDE_SECTIONS]
    targets += [link.target for menu in (LEARN_MENU, ABOUT_MENU) for link in menu.links]
    targets.append(SEARCH_PAGE_LINK[0])
    return targets


def the_cards_own_rule() -> str:
    """The declarations of the first `.nav-panel { }` rule, with its comments taken out.

    The card's own rule, not every `.nav-panel` rule in the file: the no-popover fallback sets `box-shadow: none`
    and `max-height: none` on purpose, so a search of all of them joined would accept a card with no shadow and no
    cap. The comments go because a declaration this file explains on its own line is preceded by `*/` and not by
    `;`, and a test that reads a property as absent because a comment sits in front of it fails whatever the
    stylesheet says — including when the stylesheet is right.
    """
    sheet = STYLESHEET.read_text(encoding="utf-8")
    rules = re.findall(r"(?<![\w-])\.nav-panel\s*\{([^}]*)\}", sheet)
    if not rules:
        raise AssertionError(".nav-panel has no rule")
    return re.sub(r"/\*.*?\*/", "", rules[0], flags=re.S)


class RenderedSite(unittest.TestCase):
    """The site rendered once, shared by the tests of this file."""

    @classmethod
    def setUpClass(cls):
        cls.site = load_site()
        cls.pages = render_all(cls.site)


class HeaderBarTest(RenderedSite):
    """#D60, pq-plan74#D217: one bar on every page — Status, the Categories tab, Guidance and Timeline as links of
    their own, the Learn and About menus, Search. This is the old test "a menu on every page", and the old
    "Guidance and Timeline stay outside the menu", retargeted at the new bar."""

    def test_the_bar_reads_as_d217_wrote_it(self):
        """The words themselves, not the constants they are built from: a renamed tab would otherwise pass. The
        five section tabs #D59 put here are one Categories tab since pq-plan74#D217; their sections are the
        columns of its panel, which `CategoryColumnsTest` holds to the same promises."""
        self.assertEqual([(kind, label) for kind, label in expected_bar()], [
            ("link", "Status"),
            ("tab", "Categories"),
            ("link", "Guidance"), ("link", "Timeline"),
            ("tab", "Learn"), ("tab", "About"),
            ("link", "Search"),
        ])

    def test_every_rendered_page_carries_the_same_bar_in_the_same_order(self):
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                shown = [("tab" if item.is_tab else "link", item.label) for item in bar_items(page_path, page_html)]
                self.assertEqual(shown, expected_bar())

    def test_guidance_and_timeline_are_links_in_the_bar_and_in_no_tab(self):
        # D8 of plan #72 kept them outside the Categories menu; #D59 keeps them outside every tab.
        outside = [target for target, _ in STATUS_LINKS_OUTSIDE_SECTIONS]
        self.assertEqual(outside, ["guidance.html", "timeline.html"])
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                items = bar_items(page_path, page_html)
                in_the_bar = [item.target for item in items if not item.is_tab]
                for target in outside:
                    self.assertIn(target, in_the_bar)
                in_a_tab = [link["target"] for item in items if item.is_tab for link in item.panel_links()]
                for target in outside:
                    self.assertNotIn(target, in_a_tab)

    def test_the_tab_ids_are_categories_then_learn_and_about(self):
        items = bar_items("index.html", self.pages["index.html"])
        self.assertEqual([item.menu_id for item in items if item.is_tab],
                         ["categories", LEARN_MENU.menu_id, ABOUT_MENU.menu_id])

    def test_the_columns_are_built_from_category_sections_and_nothing_else(self):
        columns = category_columns(self.site)
        self.assertEqual([(column.column_id, column.heading) for column in columns],
                         [(section_id, title) for section_id, title, _ in CATEGORY_SECTIONS])
        self.assertEqual(categories_menu(self.site).columns, tuple(columns))


class CategoryColumnsTest(RenderedSite):
    """#D62, #D82, pq-plan74#D217: the Categories panel holds one column per section, in order, each listing its
    own section's categories by title with a one-line description outside the link; no status count in the header.
    This is #73's "each category once under its section in order" and "menu link text is the category title",
    retargeted from the section tabs at the columns that replaced them."""

    def categories_panel(self, page_path: str, page_html: str):
        return next(item for item in bar_items(page_path, page_html) if item.is_tab and item.menu_id == "categories")

    def test_each_column_lists_its_sections_categories_in_order(self):
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                columns = {column["heading"]: column for column in self.categories_panel(page_path, page_html).columns()}
                for section_id, section_title, categories in CATEGORY_SECTIONS:
                    targets = [link["target"] for link in columns[section_title]["links"]]
                    self.assertEqual(targets, expected_panel_targets(section_id, categories))

    def test_the_columns_are_the_five_sections_in_order(self):
        columns = self.categories_panel("index.html", self.pages["index.html"]).columns()
        self.assertEqual([column["heading"] for column in columns],
                         [section_title for _, section_title, _ in CATEGORY_SECTIONS])

    def test_every_column_names_its_own_list_for_a_screen_reader(self):
        """Five lists in one panel run together without it. The name is a paragraph and not a heading, because a
        heading here would sit above the page's own `<h1>`; `aria-labelledby` gives the list the name instead."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                for column in self.categories_panel(page_path, page_html).columns():
                    with self.subTest(column=column["heading"]):
                        self.assertTrue(column["heading"], "a column of the Categories panel has no name")
                        self.assertEqual(column["labelled_by"], column["heading_id"],
                                         "the column's list is not named by its own heading")

    def test_a_columns_heading_id_is_one_the_build_keeps_for_itself(self):
        """A page heading taking the same id would steal the column's name. The build reserves these ids, so this
        checks the markup uses the reserved spelling and nothing else."""
        reserved = {column_heading_id(section_id) for section_id, _, _ in CATEGORY_SECTIONS}
        shown = {column["heading_id"] for column in self.categories_panel("index.html", self.pages["index.html"]).columns()}
        self.assertEqual(shown, reserved)

    def test_the_panel_of_five_columns_is_the_wide_card_and_the_others_are_not(self):
        for item in bar_items("index.html", self.pages["index.html"]):
            if not item.is_tab:
                continue
            with self.subTest(tab=item.menu_id):
                self.assertEqual(bool(item.tab.group("wide")), item.menu_id == "categories")

    def test_every_category_is_in_exactly_one_tab_and_every_one_is_there(self):
        items = bar_items("index.html", self.pages["index.html"])
        listed = [link["target"] for item in items if item.is_tab for link in item.panel_links()]
        for category_id in CATEGORY_TITLES:
            with self.subTest(category=category_id):
                self.assertEqual(listed.count(f"{category_id}.html"), 1)
        self.assertEqual(len([target for target in listed if target.removesuffix(".html") in CATEGORY_TITLES]),
                         len(CATEGORY_TITLES))

    def test_a_category_link_reads_as_the_categorys_title(self):
        items = bar_items("index.html", self.pages["index.html"])
        shown = {link["target"]: link["label"] for item in items if item.is_tab for link in item.panel_links()}
        for category_id, title in CATEGORY_TITLES.items():
            with self.subTest(category=category_id):
                self.assertEqual(shown[f"{category_id}.html"], title)

    def test_every_link_of_a_category_column_carries_a_one_line_description_outside_the_link(self):
        """#D62, #D82: the description sits beside the link, never inside it, so the link's name stays the page's
        name. The Learn and About menus (#D60) carry none: those pages have no data file to hold one, and the
        decision asks for a description beside a *category*."""
        for column in self.categories_panel("index.html", self.pages["index.html"]).columns():
            for link in column["links"]:
                with self.subTest(column=column["heading"], link=link["target"]):
                    self.assertTrue(link["nav_line"],
                                    f"{link['target']} has no description in the {column['heading']} column")
                    self.assertNotIn(link["nav_line"], link["label"])

    def test_the_learn_and_about_menus_show_a_page_name_alone(self):
        """#D60 lists those pages by name; a description there would have no data to come from and would be prose
        written in the template. If one is ever wanted, it needs a source first."""
        for item in bar_items("index.html", self.pages["index.html"]):
            if not item.is_tab or item.menu_id not in (LEARN_MENU.menu_id, ABOUT_MENU.menu_id):
                continue
            for link in item.panel_links():
                with self.subTest(tab=item.menu_id, link=link["target"]):
                    self.assertEqual(link["nav_line"], "")
                    self.assertTrue(link["label"])

    def test_a_category_description_comes_from_its_own_data(self):
        """The line a reader sees is the category's `nav_line`, so the menu cannot drift from the category."""
        items = bar_items("index.html", self.pages["index.html"])
        shown = {link["target"]: link["nav_line"] for item in items if item.is_tab for link in item.panel_links()}
        for category_id in CATEGORY_TITLES:
            with self.subTest(category=category_id):
                self.assertEqual(shown[f"{category_id}.html"], words_of(self.site.categories[category_id]["nav_line"]))

    def test_the_header_shows_no_status_count(self):
        # #D62: "no status counts in the header". The bar's words carry no number at all.
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                found = DIGITS.findall(words_of(header_of(page_path, page_html)))
                self.assertEqual(found, [], f"the header reads a number: {found}")

    def test_the_learn_and_about_menus_list_the_pages_d60_names(self):
        items = {item.menu_id: item for item in bar_items("index.html", self.pages["index.html"]) if item.is_tab}
        self.assertEqual([link["target"] for link in items[LEARN_MENU.menu_id].panel_links()],
                         ["learn/index.html", "quantum.html", "algorithms/index.html", "terms.html"])
        self.assertEqual([link["target"] for link in items[ABOUT_MENU.menu_id].panel_links()],
                         ["gaps.html", "references.html", "about.html", "changelog.html",  # D325
                          "data.html",  # D459
                          "terms-of-use.html", "privacy.html"])

    def test_the_privacy_page_is_named_privacy_policy_in_the_menu(self):
        # #D49: the footer link, the page title and its <h1> all read "Privacy policy"; so does the menu.
        items = {item.menu_id: item for item in bar_items("index.html", self.pages["index.html"]) if item.is_tab}
        shown = {link["target"]: link["label"] for link in items[ABOUT_MENU.menu_id].panel_links()}
        self.assertEqual(shown["privacy.html"], "Privacy policy")


class ReachableFromTheHeaderTest(RenderedSite):
    """#D59, #D60: every page the site builds can be reached from the header, and the header links nothing that
    does not exist. The header links 33 pages directly; the lessons and the algorithm pages are reached through
    their index, so reachability is followed through the pages' own links, not asserted of the bar alone."""

    def test_every_header_link_lands_on_a_page_the_build_wrote(self):
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                for item in bar_items(page_path, page_html):
                    targets = [item.target] if not item.is_tab else [link["target"] for link in item.panel_links()]
                    for target in targets:
                        self.assertIn(target, self.pages, f"the header of {page_path} links {target}, which is not built")

    def test_the_header_links_every_page_d59_and_d60_name(self):
        linked = []
        for item in bar_items("index.html", self.pages["index.html"]):
            linked += [item.target] if not item.is_tab else [link["target"] for link in item.panel_links()]
        self.assertEqual(linked, every_page_in_the_bar())
        self.assertEqual(len(linked), len(set(linked)), "a page is linked twice in the header")

    def test_every_built_page_is_reachable_from_the_header(self):
        """Walk out from the header's own links: every page the build writes is reached, none orphaned."""
        reached = set()
        frontier = [target for target in every_page_in_the_bar()]
        while frontier:
            page_path = frontier.pop()
            if page_path in reached or page_path not in self.pages:
                continue
            reached.add(page_path)
            for href in ANY_LINK.findall(self.pages[page_path]):
                if href.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                frontier.append(site_path(page_path, href.partition("#")[0] or page_path))
        self.assertEqual(sorted(set(self.pages) - reached), [], "pages no reader can reach from the header")

    def test_the_lessons_and_algorithm_pages_are_reached_through_their_index(self):
        """The two pages the header links on their behalf really do list them, so the walk above is not a detour."""
        for index_path, prefix in (("learn/index.html", "learn/"), ("algorithms/index.html", "algorithms/")):
            with self.subTest(index=index_path):
                listed = {site_path(index_path, href.partition("#")[0]) for href in ANY_LINK.findall(self.pages[index_path])
                          if not href.startswith(("http://", "https://", "mailto:", "#"))}
                under = {path for path in self.pages if path.startswith(prefix) and path != index_path}
                self.assertEqual(sorted(under - listed), [], f"{index_path} does not list every page under it")


class AriaCurrentTest(RenderedSite):
    """#D59: `aria-current` marks the current page and the tab holding it. The old test checked the link alone;
    the tab is new with the section tabs, and is what tells a reader which section they are in."""

    def test_the_current_pages_link_is_the_only_one_marked(self):
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                marked = []
                for item in bar_items(page_path, page_html):
                    if item.is_tab:
                        marked += [link["target"] for link in item.panel_links()
                                   if 'aria-current="page"' in link["attributes"]]
                    elif 'aria-current="page"' in item.link.group("attributes"):
                        marked.append(item.target)
                expected = [page_path] if page_path in every_page_in_the_bar() else []
                self.assertEqual(marked, expected)

    def test_the_tab_holding_the_current_page_is_marked_and_no_other(self):
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                tabs = [item for item in bar_items(page_path, page_html) if item.is_tab]
                holding = [item.menu_id for item in tabs
                           if page_path in [link["target"] for link in item.panel_links()]]
                self.assertEqual([item.menu_id for item in tabs if item.holds_current], holding)
                self.assertLessEqual(len(holding), 1, "two tabs list the same page")

    def test_a_page_outside_the_bar_marks_nothing(self):
        """A lesson and an algorithm page are reached through an index, so no header item claims to be them."""
        outside = [path for path in self.pages if path not in every_page_in_the_bar()]
        self.assertTrue(outside, "every page is in the bar; this test has nothing to guard")
        for page_path in outside:
            with self.subTest(page=page_path):
                self.assertNotIn("aria-current", header_of(page_path, self.pages[page_path]))


class KeyboardOperationTest(RenderedSite):
    """#D59, #D61, pq-plan74#D207: the bar opens with a keyboard. The browser does that for a `<button>` that
    carries `popovertarget`; these tests assert the markup contract that makes it apply, and that nothing in the
    bar needs a script.

    None of this drives a browser: the suite runs no DOM. What a browser does with the markup is not re-tested here;
    what is tested is that the markup stays the markup a browser operates.
    """

    def test_every_tab_is_a_button_that_names_its_own_panel(self):
        """A `<button>` is focusable and activated by Enter and Space by the browser itself; a `<div>` with a
        handler is not. `popovertarget` must name that tab's own panel: the `TAB` pattern matches the id in the
        attribute against the id on the panel, so a tab wired to another tab's panel does not match at all."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                for item in bar_items(page_path, page_html):
                    if not item.is_tab:
                        continue
                    whole = item.html
                    self.assertTrue(whole.startswith('<button type="button" class="nav-tab" popovertarget="'),
                                    whole[:80])
                    wide = item.tab.group("wide") or ""
                    self.assertIn(f'<div class="nav-panel{wide}" popover id="nav-{item.menu_id}">', whole)
                    self.assertTrue(whole.endswith("</div>"), whole[-80:])

    def test_a_panel_is_a_popover_and_nothing_in_the_bar_is_a_details_any_more(self):
        """#D207: a `<details>` panel expands in the document flow, which is what pushed the page down by about
        200 px. Not one `<details>` is left in the bar — the phone "Menu" fold became a popover too (log D212),
        so the whole header is now the one primitive."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                bar = header_of(page_path, page_html)
                self.assertEqual(bar.count("<details"), 0, "the bar still holds a <details>")
                # Counted on the opening tag. `class="nav-panel"` exactly would skip the wide card, which
                # spells it `class="nav-panel nav-panel-wide"`, and `class="nav-panel` alone also counts each
                # `<p class="nav-panel-name">`, which is how this line first read 6 panels where there are 3.
                self.assertEqual(bar.count('<div class="nav-panel'), bar.count('popover id="nav-'),
                                 "a panel is not a popover")
                self.assertNotIn("nav-menu", bar, "the retired nav-menu class is still written")

    def test_every_panel_names_its_section_for_the_browsers_without_popover(self):
        """Where `popover` is unsupported the attribute is ignored and the stylesheet shows the panels in the flow
        with their tabs hidden, so each panel carries its section's name itself; otherwise those lists would stand
        open with nothing saying what each one is."""
        for item in bar_items("index.html", self.pages["index.html"]):
            if not item.is_tab:
                continue
            with self.subTest(tab=item.menu_id):
                self.assertEqual(words_of(item.tab.group("panel_name")), item.label)

    def test_the_stylesheet_takes_the_panel_out_of_the_flow_and_makes_it_a_card(self):
        """The done-when of #D207 is that nothing below a panel moves, which holds only while the panel is
        positioned: a `position: static` panel would be back in the flow even as a popover."""
        card = the_cards_own_rule()
        self.assertRegex(card, r"position:\s*(fixed|absolute)")
        # The card's own rule, not every `.nav-panel` rule in the file: the no-popover fallback below sets
        # `box-shadow: none`, so a search of all of them together would accept a card with no shadow at all.
        for wanted in ("box-shadow", "border-radius", "background"):
            with self.subTest(property=wanted):
                found = re.search(rf"(?:^|;)\s*{wanted}:\s*([^;]+)", card)
                self.assertIsNotNone(found, f".nav-panel sets no {wanted}, so it is not a floating card")
                self.assertNotEqual(found.group(1).strip(), "none", f".nav-panel sets {wanted} to none")

    def test_the_stylesheet_keeps_the_card_inside_the_window(self):
        """Measured at 390 px, the five columns stack to a card 1,473 px tall, in all three engines. The card
        follows the bar, so without a cap its last rows sit below the window where no scrolling reaches them: the
        card has to scroll inside itself. The fallback rule below puts the panel back in the flow, so the cap is
        read from the card's own rule and not from every `.nav-panel` rule joined."""
        card = the_cards_own_rule()
        height = re.search(r"(?:^|;)\s*max-height:\s*([^;]+)", card)
        self.assertIsNotNone(height, ".nav-panel sets no max-height, so a tall card runs past the window")
        self.assertNotEqual(height.group(1).strip(), "none", ".nav-panel lifts its own height cap")
        self.assertRegex(card, r"(?:^|;)\s*overflow-y:\s*(auto|scroll)",
                         "the card is capped but does not scroll, so the rows past the cap are unreachable")

    def test_the_stylesheet_marks_the_current_section_with_an_accent_bar(self):
        """#D207: the tab of the section the reader is in carries a bar in the accent colour, which is read from
        `var(--link)` and never written as a value here."""
        sheet = STYLESHEET.read_text(encoding="utf-8")
        rule = re.search(r'\.nav-tab\[aria-current="true"\]\s*\{([^}]*)\}', sheet)
        self.assertIsNotNone(rule, 'no rule for .nav-tab[aria-current="true"]')
        self.assertRegex(rule.group(1), r"border-bottom-color:\s*var\(--link\)")
        thickness = re.search(r"\.nav-tab\s*\{(?:[^}]*?)border-bottom:\s*(\d+)px", sheet)
        self.assertIsNotNone(thickness, ".nav-tab reserves no room for the accent bar")
        self.assertIn(int(thickness.group(1)), (2, 3), "the accent bar is not 2-3 px")

    def test_no_tab_overrides_what_the_browser_already_gives_it(self):
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                for item in bar_items(page_path, page_html):
                    if not item.is_tab:
                        continue
                    attributes = item.tab.group("tab_attributes")
                    for attribute in SCRIPT_ONLY_ON_A_TAB:
                        self.assertNotIn(attribute, attributes,
                                         f"the {item.menu_id} tab carries {attribute}, which the browser handles")

    def test_the_bar_carries_no_inline_event_handler(self):
        """An `onclick` would be refused by the CSP anyway (`script-src 'self'`), and would mean the bar needed one."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                bar = header_of(page_path, page_html)
                for handler in re.findall(r'\son[a-z]+="', bar):
                    self.fail(f"the header of {page_path} carries {handler.strip()} …")

    def test_every_panel_link_is_in_the_page_with_nothing_open(self):
        """No `open` and no `hidden`: a reader with no script, and a search of the page's text, still has the links."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                bar = header_of(page_path, page_html)
                self.assertNotIn("<details open", bar)
                self.assertNotIn(" open>", bar)
                self.assertNotIn("hidden", bar)
                reachable = []
                for item in bar_items(page_path, page_html):
                    reachable += [item.target] if not item.is_tab else [link["target"] for link in item.panel_links()]
                self.assertEqual(reachable, every_page_in_the_bar())

    def test_the_script_does_nothing_for_the_header_at_all(self):
        """Read from `static/site.js`, not from a browser. #D207 moved four behaviours to the primitive -- one
        panel open at a time, Escape, the click outside, the focus coming back -- and log D212 made the phone
        drawer a popover as well, which took the last two: Escape on the drawer, and closing the inner panel
        before the drawer that holds it. So the script owes the header nothing, and the right assertion is that
        it touches none of it. A behaviour added back here should first be shown missing in all three engines."""
        source = SITE_SCRIPT.read_text(encoding="utf-8")
        retired = ("closeThePhoneMenuOnEscape", "setUpNavMenus", "details.nav-menu", "details.nav-fold",
                   "showPopover", "hidePopover", ":popover-open", ".nav-panel", ".nav-tab", ".nav-fold",
                   ".site-nav")
        for name in retired:
            with self.subTest(retired=name):
                self.assertNotIn(name, source, f"the script still works the header by hand ({name})")


def css_blocks(sheet: str, opening: str) -> list[str]:
    """The text inside every at-rule block whose header is `opening`, braces counted so a nested block is kept.

    Every one of them, not the first: the stylesheet carries three `@supports not selector(:popover-open)` blocks
    -- the nav's, the drawer's and the help's -- and a test that read only the first would report a rule missing
    because another block holds it. That is how this file's own fallback test failed the day the nav gained a
    block of its own, ahead of the drawer's."""
    blocks, at = [], 0
    while True:
        try:
            start = sheet.index(opening, at) + len(opening)
        except ValueError:
            return blocks
        depth, at = 1, start
        while depth:
            depth += {"{": 1, "}": -1}.get(sheet[at], 0)
            at += 1
        blocks.append(sheet[start:at - 1])


def css_block(sheet: str, opening: str) -> str:
    """The first such block, for a header the stylesheet writes once."""
    return css_blocks(sheet, opening)[0]


def declarations_for(block: str, selector: str) -> list[str]:
    """Every declaration list of the rules in `block` whose selector list names `selector` exactly.

    The selector is matched as a whole entry of a comma-separated list, so `.nav-panel a` is never found by
    looking for `.nav-panel`, and a rule that groups several rows is read for each of them.

    Comments are dropped first: a rule that a comment explains carries that comment into its selector text, and the
    rule for the theme row -- the one the comment is longest about -- was invisible to this helper until it did."""
    block = re.sub(r"/\*.*?\*/", "", block, flags=re.S)
    found = []
    for selectors, body in re.findall(r"([^{}]+)\{([^{}]*)\}", block):
        if any(part.strip() == selector for part in selectors.split(",")):
            found.append(body)
    return found


class PhoneMenuTest(RenderedSite):
    """The phone menu, rebuilt in plan #74 as a drawer (log D212, from pq-plan74#D-74-12).

    **This replaces the `<details>`-fold tests of plan #73** (pq-plan73#D61). That fold expanded in the page flow,
    its items wrapped like a sentence and its rows measured 16 to 22 px at 390 px, so the markup those tests
    described is gone. Every promise they made is made again here, against the drawer, with nothing dropped:

    - one "Menu" control wrapping the whole bar, on every page, labelled "Menu" -> `test_one_drawer_...`
    - the menu starts closed, so a phone opens it                               -> `test_the_drawer_starts_closed...`
    - from the breakpoint up the stylesheet lays the bar out as a bar           -> `test_the_stylesheet_lays_...`
    - a focus ring on the "Menu" control and on the section tabs                -> `test_every_control_...`
    - the header is not sticky                                                  -> `test_the_header_is_not_sticky`

    and three the fold never made: the rows a reader taps are at least 44 px tall, Search leads the drawer, and
    the drawer covers the page instead of pushing it down.

    **What this file can and cannot see.** The suite runs no DOM, so the behaviour is asserted as the markup and
    stylesheet contract that makes the browser's own popover behaviour apply - the button's `popovertarget`
    naming the drawer, a bare `popover` attribute (so Escape and the click outside are the browser's), and the
    declarations that give each row its height. The heights themselves are measured in a browser, at 390 x 844,
    and reported with the task; `pwdock` is what sees them.
    """

    def test_one_drawer_holds_the_whole_bar_on_every_page(self):
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                drawer = PHONE_DRAWER.match(header_of(page_path, page_html))
                self.assertIsNotNone(drawer, "the bar is not one 'Menu' button and one drawer around one list")
                # "One 'Menu' button" is the person's own word for it (#D61), so the word is written out here and
                # not read from `PHONE_MENU_LABEL`: a test that reads the constant would accept any renaming.
                self.assertEqual(drawer.group("label"), "Menu")
                self.assertEqual(PHONE_MENU_LABEL, "Menu")
                # The button has to name the drawer, or tapping "Menu" opens nothing.
                self.assertEqual(drawer.group("target"), drawer.group("drawer_id"))
                self.assertEqual(header_of(page_path, page_html).count('class="nav-fold"'), 1)
                self.assertEqual(header_of(page_path, page_html).count('class="nav-items"'), 1)

    def test_the_drawer_starts_closed_and_is_an_auto_popover(self):
        """A popover is closed until something opens it, and `popover` with no value is the auto kind: the browser
        then answers Escape, the click outside and the focus going back to the button. `popover="manual"` would
        give up all three and leave them to be written by hand."""
        bar = header_of("index.html", self.pages["index.html"])
        self.assertIn(f'<div popover id="{PHONE_DRAWER_ID}" class="nav-fold">', bar)
        self.assertNotIn("popover=", bar.split('class="nav-items"')[0].replace("popovertarget=", ""))

    def test_search_leads_the_drawer_and_the_bar_keeps_its_own_search_link(self):
        """A reader who opens the menu to look something up reaches Search first, without scrolling past every
        section; the bar's own Search link stays last, where pq-plan73#D59 put it, and the stylesheet shows one of
        the two per width."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                drawer = PHONE_DRAWER.match(header_of(page_path, page_html))
                head = drawer.group("head")
                self.assertIn('class="nav-drawer-search"', head)
                self.assertIn(SEARCH_PAGE_LINK[1], head)
                self.assertIn("popovertargetaction=\"hide\"", head, "the drawer has no way to close by tap")
        # the bar's own Search link is still the last item, and carries the class the phone rules hide it by
        items = bar_items("index.html", self.pages["index.html"])
        self.assertEqual(items[-1].label, SEARCH_PAGE_LINK[1])
        self.assertIn(SEARCH_ITEM_CLASS, header_of("index.html", self.pages["index.html"]))

    def test_the_theme_menu_is_in_the_built_html_and_the_script_only_wires_it(self):
        """pq-plan74 moves the theme menu off the header's brand line, where it cost width on every page, into the
        menu's own list -- and out of the script, which used to build it after the first paint and move everything
        below it once. Rendered here it is laid out with the header: measured 0.000 against 0.019 before."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                items = PHONE_DRAWER.match(header_of(page_path, page_html)).group("inside")
                self.assertIn('<li class="nav-item nav-theme"><div class="theme-switch">', items)
                self.assertIn(f'<select id="{THEME_SELECT_ID}">', items)
                self.assertGreater(items.index("nav-theme"), items.index(SEARCH_ITEM_CLASS),
                                   "the theme row leads the bar instead of closing it")
                # no choice is rendered: which one is chosen lives in the reader's browser, so the script sets it
                self.assertNotIn("selected", items)
        script = THEME_SCRIPT.read_text(encoding="utf-8")
        self.assertIn('getElementById("theme-select")', script)
        self.assertNotIn("createElement", script)  # it wires the rendered control; it does not build one
        self.assertIn("select.value = savedChoice()", script)

    def test_the_theme_menu_is_never_drawn_on_a_page_the_script_did_not_reach(self):
        """The control ships in every page, so without the script it would be a menu that changes nothing -- the
        reserved-control fault D204 leaves to the maintainer for the filter box. The stylesheet draws it only once
        theme.js has marked the page, and theme.js is in <head> without defer so the mark lands before the first
        paint: measured display `none` with JavaScript off, `block` with it on, and 0.000 of layout shift."""
        sheet = STYLESHEET.read_text(encoding="utf-8")
        self.assertTrue(any("display: none" in body for body in declarations_for(sheet, ".nav-theme")),
                        "the theme row is drawn before the script has marked the page")
        self.assertTrue(declarations_for(sheet, ".js .nav-theme"), "nothing ever reveals the theme row")
        script = THEME_SCRIPT.read_text(encoding="utf-8")
        self.assertIn('" js"', script.replace("'", '"'))
        # the mark is set at the top level, not on DOMContentLoaded: after first paint it would move the page
        mark_line = [line for line in script.splitlines() if "root.className" in line]
        self.assertEqual(len(mark_line), 1, "the mark is set in more than one place")
        # two spaces: the top level of the script's own function, so it runs as the script is parsed. Inside a
        # DOMContentLoaded handler it would land after the first paint and move the page, which is the fault it
        # exists to avoid -- and that handler is below it, for the wiring, which does belong there.
        self.assertTrue(mark_line[0].startswith("  ") and not mark_line[0].startswith("   "),
                        f"the mark is nested, so it does not run before the first paint: {mark_line[0]!r}")
        self.assertLess(script.index("root.className"), script.index("DOMContentLoaded"))
        template = (ROOT / "templates" / "base.html").read_text(encoding="utf-8")
        self.assertIn('<script src="${root}theme.js"></script>', template)  # in <head>, and not deferred
        self.assertLess(template.index("theme.js"), template.index("</head>"))

    def test_the_stylesheet_lays_the_bar_out_as_a_bar_from_the_breakpoint_up(self):
        """Above the phone breakpoint the drawer is not a drawer: the same element lays out in the flow and the
        "Menu" button and the drawer's head are hidden. A closed popover is `display: none` in the browser's own
        sheet, so the rule has to put the display back."""
        sheet = STYLESHEET.read_text(encoding="utf-8")
        block = css_block(sheet, f"@media (min-width: {PHONE_BREAKPOINT_ABOVE}) {{")
        self.assertIn(".nav-fold:not(:popover-open)", block)
        self.assertIn("display: block", block)
        self.assertIn("position: static", block)
        for hidden in (".nav-fold-tab", ".nav-drawer-head"):
            self.assertTrue(any("display: none" in body for body in declarations_for(block, hidden)),
                            f"{hidden} is still shown above the breakpoint")

    def test_the_theme_menu_is_a_row_of_the_menu_at_every_width(self):
        """It was moved off the brand line for the 390 px header, where width is scarce, and it was briefly taken
        off the wide bar as well, for 29 px of header height. It is back there on design grounds: a reader of the
        long tables is the one most likely to want to override their system theme for this site, and a wide screen
        is where those tables are read. The height is paid once the bar is short enough to hold it on one line."""
        sheet = STYLESHEET.read_text(encoding="utf-8")
        above = css_block(sheet, f"@media (min-width: {PHONE_BREAKPOINT_ABOVE}) {{")
        self.assertFalse(any("display: none" in body for body in declarations_for(above, ".nav-theme")),
                         "the theme row is hidden above the breakpoint: a wide screen cannot override the theme")
        phone = css_block(sheet, "@media (max-width: 40rem) {")
        self.assertTrue(declarations_for(phone, ".nav-theme"), "the theme row has no rule in the phone block")

    def test_a_browser_without_the_popover_api_hides_the_controls_that_would_do_nothing(self):
        """D93 brought the Popover API into this site with a fallback beside it. Where the API is missing the
        attribute is inert, so the drawer is an ordinary block that is always shown and the whole bar reads as a
        list; the two buttons that could then open and close nothing are hidden instead of lying."""
        sheet = STYLESHEET.read_text(encoding="utf-8")
        blocks = css_blocks(sheet, "@supports not selector(:popover-open) {")
        for hidden in (".nav-fold-tab", ".nav-close"):
            shown = [body for block in blocks for body in declarations_for(block, hidden)]
            self.assertTrue(any("display: none" in body for body in shown),
                            f"{hidden} does nothing without the Popover API and is still shown")

    def test_every_row_a_reader_taps_is_at_least_44_px_tall_on_a_phone(self):
        """WCAG 2.2 asks 24 px for a target (2.5.8, AA) and 44 for the larger one (2.5.5, AAA); plan #74 asks 44.
        At 390 px the rows measured 16 px (the bar's own links), 22 (a group's row) and 24 (a panel link); none of
        them reached 44. A row dropped from the phone block, or shrunk, fails this test.

        The list of controls is **read from the built page**, not written down here. A hard-coded list checks the
        markup of the day it was written: when the desktop task renames the group's row, a selector naming the old
        name matches nothing and the check passes on a menu that has a short row in it. Reading the page means a
        control added to the drawer later is checked the day it is added, and one renamed fails until its new name
        carries the height. The browser measurement is in the Playwright spec; this is what the suite can hold."""
        block = css_block(STYLESHEET.read_text(encoding="utf-8"), "@media (max-width: 40rem) {")
        rules = re.findall(r"([^{}]+)\{([^{}]*)\}", re.sub(r"/\*.*?\*/", "", block, flags=re.S))
        selectors = [part.strip() for group, body in rules if TARGET_HEIGHT in body
                     for part in group.split(",")]
        # A control this block hides is not a target, so it is not asked for a height. The tabs are hidden here
        # under pq-plan74#D217 option A -- each panel is part of the drawer, so there is nothing to open -- and
        # they stay in the markup, because the same markup serves the wide bar. The exemption is deliberately
        # narrow: only a selector naming the control itself counts, never one naming an ancestor, and what is
        # left visible is measured in a browser by `drawer-rows.spec.mjs` in all three engines.
        hidden = [part.strip() for group, body in rules if "display: none" in body
                  for part in group.split(",")]
        for page_path, page_html in self.pages.items():
            parser = _Controls()
            parser.feed(PHONE_DRAWER.match(header_of(page_path, page_html)).group(0))
            parser.close()
            self.assertTrue(parser.controls, f"{page_path}: no tappable control found in the drawer at all")
            for path in parser.controls:
                shown = " > ".join(f"{tag}{''.join('.' + name for name in sorted(classes))}" for tag, classes in path)
                with self.subTest(page=page_path, control=shown[-90:]):
                    if any(_selector_matches(selector, path) for selector in hidden):
                        continue
                    self.assertTrue(any(_selector_matches(selector, path) for selector in selectors),
                                    f"{page_path}: no rule in the phone block gives this control "
                                    f"{TARGET_HEIGHT}, and none hides it: {shown[-200:]}")

    def test_a_panel_is_part_of_the_drawer_on_a_phone_and_not_a_card_over_it(self):
        """pq-plan74#D217 option A. A panel shown in the top layer inside the drawer was measured, at 390 px, to
        cost two things no reader should pay: Escape left the focus off its tab in Chromium, Firefox and WebKit,
        and in Firefox the open card covered the next row so it could not be tapped. In the drawer's flow neither
        is possible — a block cannot overlap its siblings, and there is one popover left to close, the drawer.

        Read from the stylesheet, because the suite runs no browser; the behaviour itself is measured by
        `nav-popover.spec.mjs`, whose phone test asserts the computed `position` and the focus return."""
        sheet = STYLESHEET.read_text(encoding="utf-8")
        block = css_block(sheet, "@media (max-width: 40rem) {")
        in_the_flow = declarations_for(block, ".nav-panel:not(:popover-open)")
        self.assertTrue(in_the_flow, "the phone block does not show the closed panels in the drawer's flow")
        for wanted in ("display: block", "position: static"):
            with self.subTest(declaration=wanted):
                self.assertTrue(any(wanted in body for body in in_the_flow),
                                f"a panel in the drawer does not declare {wanted}, so it floats over the drawer")
        # The tabs are hidden here, so each panel's own name is the only thing that says which section it is.
        name = declarations_for(block, ".nav-panel-name")
        self.assertTrue(name, "the phone block says nothing about the panels' names")
        self.assertFalse(any("display: none" in body for body in name),
                         "the section names are hidden on a phone, leaving the rows with no section at all")

    def test_the_open_drawer_covers_the_page_instead_of_pushing_it_down(self):
        """The defect the drawer replaces: a `<details>` fold expands in the flow, so opening the menu moved the
        page under it. A popover fixed to the viewport cannot, whatever it holds — which is also what lets a group
        inside it expand without anything a reader can see moving."""
        sheet = STYLESHEET.read_text(encoding="utf-8")
        block = css_block(sheet, "@media (max-width: 40rem) {")
        bodies = declarations_for(block, ".nav-fold:popover-open")
        self.assertTrue(bodies, "the open drawer has no rule in the phone block")
        self.assertIn("position: fixed", bodies[0])
        self.assertIn("inset: 0", bodies[0])

    def test_every_control_of_the_menu_shows_a_focus_ring(self):
        """A keyboard reader has to see where the focus is; the browser's own ring is removed by no rule here."""
        sheet = STYLESHEET.read_text(encoding="utf-8")
        for selector in (".nav-fold-tab:focus-visible", ".nav-tab:focus-visible", ".nav-close:focus-visible"):
            with self.subTest(selector=selector):
                rule = re.search(re.escape(selector) + r"\s*\{([^}]*)\}", sheet)
                self.assertIsNotNone(rule, f"{selector} has no rule")
                self.assertIn("outline", rule.group(1))
        self.assertNotRegex(sheet, r"\.(nav-fold-tab|nav-close|nav-tab)[^{]*\{[^}]*outline:\s*none")

    def test_the_header_is_not_sticky(self):
        """log D150 keeps the header scrolling with the page. Since pq-plan74#D207 an open panel covers the page
        instead of pushing it down, so the decision no longer rests on that; it stands on its own. The phone
        drawer is fixed to the viewport, but it is not the header: this reads the `.site-header` rules alone."""
        sheet = STYLESHEET.read_text(encoding="utf-8")
        for rule in re.findall(r"\.site-header[^{]*\{([^}]*)\}", sheet):
            self.assertNotIn("position: sticky", rule)
            self.assertNotIn("position: fixed", rule)


class AllCategoriesRowTest(RenderedSite):
    """pq-plan74#D233: the row across the foot of the Categories panel, out to the whole table.

    The maintainer asked for "an all categories hypertext when you select the categories menu". It is a link and
    nothing else, so the header still runs no script of its own (#D207): no test here reads `site.js`, because
    there is nothing of this in it.

    Each assertion below was watched to fail with the thing it guards broken; the mutation is named in the test.
    The rendered height of the row at 390 px is measured in a browser, not read from the declaration -- D225
    records that the 44 px guard asserts a rule exists, not that a row renders at 44 px, so a declaration is not
    evidence here. The numbers are reported with the task.
    """

    def test_the_categories_panel_ends_with_the_row_and_the_other_panels_do_not(self):
        """A panel's foot row is the way out to a page that is all of what the panel lists. Learn and About have
        no such page, so a row there would have nowhere to go.

        Mutation watched to fail: `ALL_CATEGORIES_LINK` given to `LEARN_MENU` as well -- this test failing."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                tabs = {item.menu_id: item for item in bar_items(page_path, page_html) if item.is_tab}
                self.assertIsNotNone(tabs["categories"].tab.group("foot"), "the Categories panel has no way out")
                for menu_id in ("learn", "about"):
                    self.assertIsNone(tabs[menu_id].tab.group("foot"), f"the {menu_id} panel has a foot row")

    def test_the_row_goes_to_the_table_where_every_category_stands(self):
        """The link has to reach the heading of the home page's status table from whatever folder the page sits in,
        and the heading has to be there to reach: `build.py` fails on a dangling anchor, measured at 65 errors when
        the anchor was deliberately misspelt.

        Mutation watched to fail: the row pointed at `index.html` with no anchor -- this test failing."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                foot = next(item for item in bar_items(page_path, page_html) if item.is_tab
                            and item.menu_id == "categories").tab.group("foot")
                href = re.search(r'href="([^"]*)"', foot).group(1)
                self.assertEqual(site_path(page_path, href), f"index.html#{HOME_CATEGORIES_ANCHOR}")
                self.assertEqual(href.count("#"), 1)
        home = self.pages["index.html"]
        self.assertIn(f'<h2 id="{HOME_CATEGORIES_ANCHOR}">Where each category stands</h2>', home)
        self.assertEqual(home.count(f'id="{HOME_CATEGORIES_ANCHOR}"'), 1)

    def test_the_rows_words_say_where_it_goes(self):
        """#D28: a link's text says where it goes. "All categories" alone would promise a list, and the page it
        opens shows each category's status, which is a different thing and the reason the table is worth reaching.

        Mutation watched to fail: the label cut to "All categories" -- this test failing."""
        self.assertEqual(ALL_CATEGORIES_LINK.label, "All categories, and where each one stands")
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                self.assertIn(">All categories, and where each one stands</a>", page_html)

    def test_the_row_is_not_a_sixth_column_and_is_ruled_off_from_the_five(self):
        """A sixth column would read as a sixth section; a row with only space above it would read as that
        column's first line. The rule above it is what says "this is not one of those".

        Mutation watched to fail: `border-top` dropped from `.nav-panel-all` -- this test failing."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                item = next(it for it in bar_items(page_path, page_html) if it.is_tab and it.menu_id == "categories")
                self.assertEqual(len(item.columns()), len(CATEGORY_SECTIONS), "the row became a column")
                self.assertNotIn("nav-panel-all", item.tab.group("panel"), "the row is inside the list of columns")
        sheet = STYLESHEET.read_text(encoding="utf-8")
        rule = re.search(r"\.nav-panel-all\s*\{([^}]*)\}", sheet)
        self.assertIsNotNone(rule, ".nav-panel-all has no rule")
        self.assertIn("border-top", rule.group(1), "nothing separates the row from the columns")

    def test_the_row_is_a_link_and_the_header_still_runs_no_script_for_it(self):
        """#D207: a hand-written copy of a browser behaviour is a second answer that can disagree with it. A link
        needs no behaviour at all, so nothing was added back to `site.js` for this row.

        Mutation watched to fail: the row rendered as a `<button>` with a click handler -- this test failing."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                foot = next(it for it in bar_items(page_path, page_html) if it.is_tab
                            and it.menu_id == "categories").tab.group("foot")
                self.assertIn("<a href=", foot)
                self.assertNotIn("<button", foot)
                self.assertNotRegex(foot, r'\son[a-z]+="')
        self.assertNotIn("nav-panel-all", SITE_SCRIPT.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
