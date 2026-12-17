"""The header navigation rebuilt in plan #73 (pq-plan73#D59-#D62, #D82): section tabs, the Learn and About menus,
the phone "Menu", `aria-current`, and every page reachable from the bar.

**This replaces the Categories-menu tests of plan #72** (`test_nav_72.py`, pq-readability-nav#D7). The person removed
that menu in pq-plan73#D59 and the header was rebuilt around five section tabs, so those four tests described a header
that no longer exists. Every promise they made is made again here, against the new bar, with nothing dropped:

- a menu on every page, each category once, under its section, in order -> `HeaderBarTest`, `SectionTabsTest`
- the link text is the category's title                                -> `SectionTabsTest`
- `aria-current="page"` on the current page's link alone               -> `AriaCurrentTest`, which also checks the
                                                                          tab holding it (new in #D59)
- Guidance and Timeline outside the menu                               -> `HeaderBarTest`

**What "operable by keyboard" is tested as.** The bar is native `<details>`/`<summary>`: the browser opens, closes and
announces it, and `static/site.js` only adds the W3C APG extras on top. The suite runs no DOM, so this file asserts
the markup contract that makes the native behaviour apply — a `<summary>` in the tab order, a panel inside its
`<details>`, no script-only attribute, every panel's links present while the fold is closed — and asserts that the
script never cancels the native activation. It does not drive a browser; `KeyboardOperationTest` says so per test.

The site is loaded and rendered once per class, with no rank file.
"""

from __future__ import annotations

import html
import posixpath
import re
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import PAGES
from pqsite.render.base import (
    ABOUT_MENU, LEARN_MENU, PHONE_MENU_LABEL, SEARCH_PAGE_LINK, STATUS_LINKS_OUTSIDE_SECTIONS, STATUS_PAGE_LINK,
    section_menus,
)
from pqsite.sitedata import CATEGORY_SECTIONS, CATEGORY_TITLES, MENU_PAGES_IN_SECTIONS

ROOT = Path(__file__).resolve().parents[1]
SITE_SCRIPT = ROOT / "static" / "site.js"
STYLESHEET = ROOT / "static" / "style.css"
# pq-plan73#D61: below this width the whole bar is one "Menu" disclosure, above it the summary is hidden. The
# stylesheet writes the two sides as `max-width: 40rem` and `min-width: 40.0625rem` (one device pixel apart).
PHONE_BREAKPOINT_ABOVE = "40.0625rem"

NAV = re.compile(r'<nav class="site-nav" aria-label="Site">(.*?)</nav>', re.S)
PHONE_FOLD = re.compile(
    r'<details class="nav-fold"><summary class="nav-fold-tab">(?P<label>[^<]*)</summary>'
    r'(?P<inside><ul class="nav-items">.*</ul>)</details>\Z', re.S)
NAV_ITEMS = re.compile(r'<ul class="nav-items">(.*)</ul>\Z', re.S)
TAB = re.compile(
    r'<details class="nav-menu" id="nav-(?P<menu_id>[^"]+)">'
    r'<summary(?P<summary_attributes>[^>]*)>(?P<label>.*?)</summary>'
    r'<div class="nav-panel"><ul>(?P<panel>.*)</ul></div></details>\Z', re.S)
BAR_LINK = re.compile(r'<a href="(?P<href>[^"]*)"(?P<attributes>[^>]*)>(?P<label>.*?)</a>\Z', re.S)
PANEL_ITEM = re.compile(
    r'<li><a href="(?P<href>[^"]*)"(?P<attributes>[^>]*)>(?P<label>.*?)</a>'
    r'(?:<span class="nav-line">(?P<nav_line>.*?)</span>)?</li>', re.S)
ANY_LINK = re.compile(r'href="([^"]*)"')
TAGS = re.compile(r"<[^>]+>")
DIGITS = re.compile(r"\d+")
# An attribute a tab must not carry: each one would either take the summary out of the tab order, rename the
# control the browser already names, or state an open/closed state the browser does not keep in step.
SCRIPT_ONLY_ON_A_TAB = ("tabindex", "role=", "aria-expanded", "aria-haspopup", "hidden")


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
        return 'aria-current="true"' in self.tab.group("summary_attributes")

    def panel_links(self) -> list[dict]:
        """The tab's panel, one entry per link: its target from the site root, its words and its description."""
        items = list(PANEL_ITEM.finditer(self.tab.group("panel")))
        if len(items) != self.tab.group("panel").count("<li>"):
            raise AssertionError(f"{self.page_path}: panel {self.menu_id} has an item this test cannot read")
        return [{
            "target": site_path(self.page_path, item.group("href")),
            "label": words_of(item.group("label")),
            "nav_line": words_of(item.group("nav_line") or ""),
            "attributes": item.group("attributes"),
        } for item in items]


def header_of(page_path: str, page_html: str) -> str:
    """The one header bar of a page, its `<nav>` wrapper dropped."""
    found = NAV.findall(page_html)
    if len(found) != 1:
        raise AssertionError(f"{page_path}: {len(found)} header bars; expected exactly 1")
    return found[0]


def bar_items(page_path: str, page_html: str) -> list[BarItem]:
    """The bar's top-level items in order. Split on the item class rather than on `</li>`: a panel holds `<li>` of
    its own, so the item ends at the last `</li>` of its chunk."""
    inside = PHONE_FOLD.match(header_of(page_path, page_html))
    if inside is None:
        raise AssertionError(f"{page_path}: the bar is not one 'Menu' fold around one list of items")
    items_html = NAV_ITEMS.match(inside.group("inside")).group(1)
    chunks = items_html.split('<li class="nav-item">')
    if chunks[0]:
        raise AssertionError(f"{page_path}: the item list starts with {chunks[0][:80]!r}, not with an item")
    return [BarItem(page_path, chunk[: chunk.rindex("</li>")]) for chunk in chunks[1:]]


def expected_panel_targets(section_id: str, categories: tuple[str, ...]) -> list[str]:
    """A section tab's links in order: its categories, each followed by the pages listed after it (#D48, #D83)."""
    targets = []
    for category_id in categories:
        targets.append(f"{category_id}.html")
        targets += [menu_page.page_path for menu_page in MENU_PAGES_IN_SECTIONS
                    if menu_page.section_id == section_id and menu_page.after_category == category_id]
    return targets


def expected_bar() -> list[tuple[str, str]]:
    """The bar's items in order, as ("link"|"tab", label): Status, the five section tabs, Guidance and Timeline,
    Learn, About, Search (#D59, #D60)."""
    items = [("link", STATUS_PAGE_LINK[1])]
    items += [("tab", section_title) for _, section_title, _ in CATEGORY_SECTIONS]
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


class RenderedSite(unittest.TestCase):
    """The site rendered once, shared by the tests of this file."""

    @classmethod
    def setUpClass(cls):
        cls.site = load_site()
        cls.pages = render_all(cls.site)


class HeaderBarTest(RenderedSite):
    """#D59, #D60: one bar on every page — Status, a tab per section of `CATEGORY_SECTIONS`, Guidance and Timeline
    as links of their own, the Learn and About menus, Search. This is the old test "a menu on every page", and the
    old "Guidance and Timeline stay outside the menu", retargeted at the new bar."""

    def test_the_bar_reads_as_d59_and_d60_wrote_it(self):
        """The words themselves, not the constants they are built from: a renamed tab would otherwise pass."""
        self.assertEqual([(kind, label) for kind, label in expected_bar()], [
            ("link", "Status"),
            ("tab", "Networks"), ("tab", "Cross-chain & data"), ("tab", "Assets & staking"),
            ("tab", "Wallets"), ("tab", "Custody, keys & exchanges"),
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

    def test_the_tab_ids_are_the_section_ids_then_learn_and_about(self):
        items = bar_items("index.html", self.pages["index.html"])
        expected = [section_id for section_id, _, _ in CATEGORY_SECTIONS] + [LEARN_MENU.menu_id, ABOUT_MENU.menu_id]
        self.assertEqual([item.menu_id for item in items if item.is_tab], expected)

    def test_section_menus_are_built_from_category_sections_and_nothing_else(self):
        menus = section_menus(self.site)
        self.assertEqual([(menu.menu_id, menu.tab_label) for menu in menus],
                         [(section_id, title) for section_id, title, _ in CATEGORY_SECTIONS])


class SectionTabsTest(RenderedSite):
    """#D59, #D62, #D82: each tab lists its own section's categories in order, by the category's title, each with a
    one-line description outside its link; no status count in the header. This is the old tests "each category once
    under its section in order" and "menu link text is the category title"."""

    def test_each_tab_lists_its_sections_categories_in_order(self):
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                tabs = {item.menu_id: item for item in bar_items(page_path, page_html) if item.is_tab}
                for section_id, _, categories in CATEGORY_SECTIONS:
                    targets = [link["target"] for link in tabs[section_id].panel_links()]
                    self.assertEqual(targets, expected_panel_targets(section_id, categories))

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

    def test_every_link_of_a_section_tab_carries_a_one_line_description_outside_the_link(self):
        """#D62, #D82: the description sits beside the link, never inside it, so the link's name stays the page's
        name. The Learn and About menus (#D60) carry none: those pages have no data file to hold one, and the
        decision asks for a description inside a *section* tab."""
        section_ids = {section_id for section_id, _, _ in CATEGORY_SECTIONS}
        for item in bar_items("index.html", self.pages["index.html"]):
            if not item.is_tab or item.menu_id not in section_ids:
                continue
            for link in item.panel_links():
                with self.subTest(tab=item.menu_id, link=link["target"]):
                    self.assertTrue(link["nav_line"], f"{link['target']} has no description in the {item.menu_id} tab")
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
                         ["gaps.html", "references.html", "about.html", "terms-of-use.html", "privacy.html"])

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
    """#D59, #D61: the bar opens with a keyboard. The browser does that for a `<details>`/`<summary>`; these tests
    assert the markup contract that makes it apply, and that nothing in the bar needs a script.

    None of this drives a browser: the suite runs no DOM. What a browser does with the markup is not re-tested here;
    what is tested is that the markup stays the markup a browser operates.
    """

    def test_every_tab_is_a_summary_inside_its_own_details(self):
        """A `<summary>` is focusable and activated by Enter and Space by the browser itself; a `<div>` with a
        handler is not. Each panel sits inside the same `<details>`, so the browser shows and hides it."""
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                for item in bar_items(page_path, page_html):
                    if not item.is_tab:
                        continue
                    whole = item.html
                    self.assertTrue(whole.startswith('<details class="nav-menu" '), whole[:80])
                    self.assertTrue(whole.endswith("</details>"), whole[-80:])
                    opening = whole[: whole.index(">") + 1]
                    self.assertTrue(whole[len(opening):].startswith("<summary"),
                                    "the summary is not the first child of its details")

    def test_no_tab_overrides_what_the_browser_already_gives_it(self):
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                for item in bar_items(page_path, page_html):
                    if not item.is_tab:
                        continue
                    attributes = item.tab.group("summary_attributes")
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

    def test_every_panel_link_is_in_the_page_with_every_fold_closed(self):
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

    def test_the_script_adds_the_apg_extras_and_cancels_no_native_activation(self):
        """Read from `static/site.js`, not from a browser: `setUpNavMenus` must keep Escape and must never call
        `preventDefault`, which is what would stop Enter or Space from opening a tab."""
        source = SITE_SCRIPT.read_text(encoding="utf-8")
        start = source.index("function setUpNavMenus()")
        body = source[start: source.index("\n  }\n", start)]
        self.assertIn('"Escape"', body, "Escape no longer closes an open menu")
        self.assertIn(".focus()", body, "Escape no longer gives focus back to the tab")
        self.assertNotIn("preventDefault", body, "the script cancels an activation the browser handles")
        self.assertIn("setUpNavMenus();", source, "setUpNavMenus is never called")


class PhoneMenuTest(RenderedSite):
    """#D61: below about 40rem the whole bar is one "Menu" disclosure; from the breakpoint up the stylesheet hides
    that summary and shows the content. The header is not sticky (log D150 stays)."""

    def test_one_menu_disclosure_wraps_the_whole_bar_on_every_page(self):
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                fold = PHONE_FOLD.match(header_of(page_path, page_html))
                self.assertIsNotNone(fold, "the bar is not one fold around one list of items")
                # "One 'Menu' button" is the person's own word for it (#D61), so the word is written out here and
                # not read from `PHONE_MENU_LABEL`: a test that reads the constant would accept any renaming.
                self.assertEqual(fold.group("label"), "Menu")
                self.assertEqual(PHONE_MENU_LABEL, "Menu")
                self.assertEqual(header_of(page_path, page_html).count('class="nav-fold"'), 1)
                self.assertEqual(header_of(page_path, page_html).count('class="nav-items"'), 1)

    def test_the_menu_fold_is_closed_so_a_phone_opens_it(self):
        bar = header_of("index.html", self.pages["index.html"])
        self.assertIn('<details class="nav-fold">', bar)
        self.assertNotIn('<details class="nav-fold" open', bar)

    def test_the_stylesheet_unfolds_the_bar_from_the_breakpoint_up(self):
        """Above the phone breakpoint the "Menu" summary is hidden and the content always shown, so the bar reads
        as a bar. A browser without `::details-content` keeps a working disclosure instead, which is why the rule
        sits inside the `@supports`."""
        sheet = STYLESHEET.read_text(encoding="utf-8")
        rule = re.search(
            r"@media \(min-width: " + re.escape(PHONE_BREAKPOINT_ABOVE) + r"\) \{\s*"
            r"@supports selector\(::details-content\) \{(?P<inside>.*?)\}\s*\}", sheet, re.S)
        self.assertIsNotNone(rule, f"no min-width {PHONE_BREAKPOINT_ABOVE} rule guarded by @supports ::details-content")
        inside = rule.group("inside")
        self.assertIn(".nav-fold::details-content", inside)
        self.assertIn("content-visibility: visible", inside)
        self.assertIn(".nav-fold > .nav-fold-tab", inside)
        self.assertIn("display: none", inside)

    def test_the_menu_tab_and_the_section_tabs_show_a_focus_ring(self):
        """A keyboard reader has to see where the focus is; the browser's own ring is removed by no rule here."""
        sheet = STYLESHEET.read_text(encoding="utf-8")
        for selector in (".nav-fold-tab:focus-visible", ".nav-menu > summary:focus-visible"):
            with self.subTest(selector=selector):
                rule = re.search(re.escape(selector) + r"\s*\{([^}]*)\}", sheet)
                self.assertIsNotNone(rule, f"{selector} has no rule")
                self.assertIn("outline", rule.group(1))
        self.assertNotRegex(sheet, r"\.(nav-fold-tab|nav-menu > summary)[^{]*\{[^}]*outline:\s*none")

    def test_the_header_is_not_sticky(self):
        """log D150: an open panel pushes the page down instead of covering it, which needs a header that scrolls."""
        sheet = STYLESHEET.read_text(encoding="utf-8")
        for rule in re.findall(r"\.site-header[^{]*\{([^}]*)\}", sheet):
            self.assertNotIn("position: sticky", rule)
            self.assertNotIn("position: fixed", rule)


if __name__ == "__main__":
    unittest.main()
