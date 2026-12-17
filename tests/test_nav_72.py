"""Navigation and the home page (plan pq-readability-nav #72: US1, US2, US3; D6, D7, D8, D10).

The header's Categories menu on every page, the breadcrumb and "In this section" line on the 19 category pages, and
the home page grouped in the five sections with one stacked bar per table row. The site is loaded and rendered once,
with no rank file; every count is read from the rendered table, never typed here.
"""

from __future__ import annotations

import html
import posixpath
import re
import unittest
from pathlib import Path
from unittest import mock

from pqsite import sitedata
from pqsite.render import PAGES
from pqsite.render.base import STATUS_NAV
from pqsite.sitedata import CATEGORY_SECTIONS, CATEGORY_TITLES, LEGEND, MENU_PAGES_IN_SECTIONS

ROOT = Path(__file__).resolve().parents[1]
# Fixed by the plan (§3 Navigation, pq-readability-nav#D6): five sections holding the 19 categories.
SECTION_COUNT = 5
CATEGORY_COUNT = 19
NOT_RECORDED_WORD = "not recorded"
# Pages the menu lists beside the categories, each after the category of its section it follows (pq-plan73#D48):
# today Node upgrades, third in Networks (the person, 2026-12-16: Blockchains, Bitcoin layers, Node upgrades).
MENU_PAGE_PATHS = frozenset(menu_page.page_path for menu_page in MENU_PAGES_IN_SECTIONS)


def expected_menu_links() -> list[str]:
    """Every link of the menu, in order: each section's categories, each followed by the pages listed after it."""
    links = []
    for section_id, _, members in CATEGORY_SECTIONS:
        for category in members:
            links.append(category_page(category))
            links += [menu_page.page_path for menu_page in MENU_PAGES_IN_SECTIONS
                      if menu_page.section_id == section_id and menu_page.after_category == category]
    return links

MENU = re.compile(r'<details class="cat-menu"><summary>Categories</summary>(.*?)</details>', re.S)
MENU_SECTION = re.compile(r'<p class="cat-menu-head" id="cm-([^"]+)">(.*?)</p><ul aria-labelledby="cm-([^"]+)">(.*?)</ul>', re.S)
LINK = re.compile(r'<a href="([^"]+)"([^>]*)>(.*?)</a>', re.S)
BREADCRUMB = re.compile(r'<nav class="breadcrumb" aria-label="Breadcrumb"><ol>(.*?)</ol></nav>', re.S)
SIBLINGS = re.compile(r'<p class="section-siblings">In this section: (.*?)</p>', re.S)
SECTION_ROW = re.compile(r'<tr class="section-row" id="s-([^"]+)"><th scope="rowgroup"[^>]*>(.*?)</th></tr>')


def load_site() -> sitedata.Site:
    return sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")


def render_all(site: sitedata.Site) -> dict[str, str]:
    pages: dict[str, str] = {}
    for render_group in PAGES.values():
        pages.update(render_group(site))
    return pages


def site_path(page_path: str, href: str) -> str:
    """A link as written on `page_path`, as a path from the site root ("../chains.html" on learn/x.html -> chains.html)."""
    return posixpath.normpath(posixpath.join(posixpath.dirname(page_path), href))


def menu_of(page_html: str) -> str:
    found = MENU.findall(page_html)
    if len(found) != 1:
        raise AssertionError(f"{len(found)} Categories menus on the page; expected 1")
    return found[0]


def category_page(category_id: str) -> str:
    return f"{category_id}.html"


class CategoriesMenuTest(unittest.TestCase):
    """US1 Find a category: a `<details>` menu on every page, each of the 19 category links once, under the five
    section labels in order; the current page's link has `aria-current="page"` (D7).

    The person removed that menu in pq-plan73#D59: the five sections are now tabs of their own in one header bar.
    The four methods that read its markup are skipped, left whole as the record of what the old header promised,
    and T20 of plan #73 rewrites them. The four that read `CATEGORY_SECTIONS` and `STATUS_NAV` still pass and still
    guard what the new tabs are built from, the tab order among them, so they keep running."""

    @classmethod
    def setUpClass(cls):
        cls.pages = render_all(load_site())

    def test_the_plan_fixes_19_categories_in_5_sections(self):
        self.assertEqual(len(CATEGORY_SECTIONS), SECTION_COUNT)
        self.assertEqual(len(CATEGORY_TITLES), CATEGORY_COUNT)

    def test_every_section_names_only_real_categories_and_every_category_is_in_exactly_one(self):
        listed = [category for _, _, members in CATEGORY_SECTIONS for category in members]
        for category in listed:
            with self.subTest(category=category):
                self.assertIn(category, CATEGORY_TITLES)
        for category in CATEGORY_TITLES:
            with self.subTest(category=category):
                self.assertEqual(listed.count(category), 1)

    def test_the_sections_are_the_plans_five_in_order(self):
        # §3 Navigation, D6: the section ids, labels and members, in this order.
        expected = (
            ("networks", "Networks", ("chains", "bitcoin-layers", "rollup-proofs", "permissioned-ledgers", "privacy-protocols")),
            ("cross-chain", "Cross-chain & data", ("bridges", "oracles")),
            ("assets", "Assets & staking", ("stablecoins", "wrapped-assets", "staking")),
            ("wallets", "Wallets", ("hardware-wallets", "software-wallets", "smart-wallets")),
            ("custody-keys", "Custody, keys & exchanges", ("custody", "mpc-wallets", "hsm-kms", "software-kms", "enclaves", "exchanges")),
        )
        self.assertEqual(CATEGORY_SECTIONS, expected)

    def test_status_nav_lists_the_categories_in_category_titles_order_then_guidance_and_timeline(self):
        expected = tuple((category_page(category_id), title) for category_id, title in CATEGORY_TITLES.items())
        expected += (("guidance.html", "Guidance"), ("timeline.html", "Timeline"))
        self.assertEqual(STATUS_NAV, expected)

    @unittest.skip("the Categories menu is gone, pq-plan73#D59; T20 rewrites these")
    def test_a_menu_on_every_page_with_each_category_once_under_its_section_in_order(self):
        expected_sections = [(section_id, title) for section_id, title, _ in CATEGORY_SECTIONS]
        expected_links = expected_menu_links()
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                sections = MENU_SECTION.findall(menu_of(page_html))
                self.assertEqual([(head_id, html.unescape(label)) for head_id, label, _, _ in sections], expected_sections)
                for head_id, _, list_label, _ in sections:
                    self.assertEqual(list_label, head_id, "each list is labelled by its section's name")
                links = [site_path(page_path, href) for _, _, _, items in sections for href, _, _ in LINK.findall(items)]
                self.assertEqual(links, expected_links)
                self.assertEqual(len(set(links)), CATEGORY_COUNT + len(MENU_PAGES_IN_SECTIONS))

    @unittest.skip("the Categories menu is gone, pq-plan73#D59; T20 rewrites these")
    def test_menu_link_text_is_the_category_title(self):
        page_html = self.pages["index.html"]
        texts = {site_path("index.html", href): html.unescape(text) for href, _, text in LINK.findall(menu_of(page_html))}
        for category_id, title in CATEGORY_TITLES.items():
            with self.subTest(category=category_id):
                self.assertEqual(texts[category_page(category_id)], title)

    @unittest.skip("the Categories menu is gone, pq-plan73#D59; T20 rewrites these")
    def test_aria_current_on_the_current_categorys_link_only(self):
        for page_path, page_html in self.pages.items():
            with self.subTest(page=page_path):
                current = [site_path(page_path, href) for href, attributes, _ in LINK.findall(menu_of(page_html))
                           if 'aria-current="page"' in attributes]
                in_the_menu = page_path.removesuffix(".html") in CATEGORY_TITLES or page_path in MENU_PAGE_PATHS
                self.assertEqual(current, [page_path] if in_the_menu else [])

    @unittest.skip("the Categories menu is gone, pq-plan73#D59; T20 rewrites these")
    def test_guidance_and_timeline_stay_outside_the_menu(self):
        # D8: Guidance and Timeline stay outside the menu, as links after it.
        page_html = self.pages["index.html"]
        menu = menu_of(page_html)
        self.assertNotIn("guidance.html", menu)
        self.assertNotIn("timeline.html", menu)
        after_menu = page_html[page_html.index("</details>"):]
        self.assertRegex(after_menu, r'^</details><ul><li><a href="guidance.html">Guidance</a></li>'
                                     r'<li><a href="timeline.html">Timeline</a></li></ul>')


class BreadcrumbTest(unittest.TestCase):
    """US2 Know where I am: on each of the 19 category pages a `<nav aria-label="Breadcrumb">` with an `<ol>`,
    Status › <section> › <category>; the section link goes to that section on the home page (D8); a line
    "In this section" links the section's other categories."""

    @classmethod
    def setUpClass(cls):
        cls.pages = render_all(load_site())
        cls.home_section_ids = {section_id for section_id, _ in SECTION_ROW.findall(cls.pages["index.html"])}

    def category_pages(self):
        for section_id, section_title, members in CATEGORY_SECTIONS:
            for category_id in members:
                yield section_id, section_title, members, category_id, self.pages[category_page(category_id)]

    def test_all_19_category_pages_are_rendered(self):
        rendered = [category_id for category_id in CATEGORY_TITLES if category_page(category_id) in self.pages]
        self.assertEqual(len(rendered), CATEGORY_COUNT)

    def test_one_breadcrumb_of_three_items_before_the_h1(self):
        for _, _, _, category_id, page_html in self.category_pages():
            with self.subTest(category=category_id):
                crumbs = BREADCRUMB.findall(page_html)
                self.assertEqual(len(crumbs), 1)
                self.assertEqual(crumbs[0].count("<li>"), 3)
                self.assertEqual(crumbs[0].count("</li>"), 3)
                self.assertLess(page_html.index('<nav class="breadcrumb"'), page_html.index("<h1>"))

    def test_the_crumbs_are_status_section_category(self):
        for section_id, section_title, _, category_id, page_html in self.category_pages():
            with self.subTest(category=category_id):
                links = LINK.findall(BREADCRUMB.search(page_html).group(1))
                self.assertEqual([(href, html.unescape(text)) for href, _, text in links], [
                    ("index.html", "Status"),
                    (f"index.html#s-{section_id}", section_title),
                    (category_page(category_id), CATEGORY_TITLES[category_id]),
                ])

    def test_the_section_link_resolves_on_the_home_page(self):
        for section_id, _, _, category_id, _ in self.category_pages():
            with self.subTest(category=category_id):
                self.assertIn(section_id, self.home_section_ids)

    def test_the_last_crumb_alone_has_aria_current(self):
        for _, _, _, category_id, page_html in self.category_pages():
            with self.subTest(category=category_id):
                links = LINK.findall(BREADCRUMB.search(page_html).group(1))
                self.assertEqual(['aria-current="page"' in attributes for _, attributes, _ in links], [False, False, True])

    def test_in_this_section_links_every_other_category_of_the_section_and_not_the_page(self):
        for _, _, members, category_id, page_html in self.category_pages():
            with self.subTest(category=category_id):
                lines = SIBLINGS.findall(page_html)
                self.assertEqual(len(lines), 1)
                linked = [href for href, _, _ in LINK.findall(lines[0])]
                self.assertEqual(linked, [category_page(other) for other in members if other != category_id])
                self.assertNotIn(category_page(category_id), linked)
                self.assertLess(page_html.index('<p class="section-siblings">'), page_html.index("<h1>"))

    def test_no_breadcrumb_on_pages_other_than_the_categories(self):
        for page_path, page_html in self.pages.items():
            if page_path.removesuffix(".html") in CATEGORY_TITLES:
                continue
            with self.subTest(page=page_path):
                # A menu page carries the same trail (pq-plan73#D48), but never the "In this section" line.
                if page_path not in MENU_PAGE_PATHS:
                    self.assertNotIn('<nav class="breadcrumb"', page_html)
                self.assertNotIn('<p class="section-siblings">', page_html)


def table_rows(home_html: str) -> list[dict]:
    """The home table's data rows, in order: the category link, the row label, the entries cell and the per-level counts
    by the level's word, read from the cells' text."""
    table = re.search(r'<table class="overview-table">(.*?)</table>', home_html, re.S).group(1)
    rows = []
    for heading, cells in re.findall(r'<tr><th scope="row">(.*?)</th>(.*?)</tr>', table, re.S):
        href, _, title = LINK.search(heading).groups()
        label = html.unescape(re.sub(r"<[^>]+>", "", heading))
        if 'class="muted">data coming' in cells:
            rows.append({"href": href, "label": label, "counts": None})
            continue
        # the entries cell carries the data-label its phone card needs (pq-plan73#D47), as the level cells below do
        entries = re.match(r"<td[^>]*>(\d+)(?: <span class=\"muted\">\((\d+) not recorded\)</span>)?</td>", cells)
        levels = re.findall(r'<td[^>]*aria-label="(\d+) ([^"]+)">(?:<strong>)?(\d+)(?:</strong>)?</td>', cells)
        counts = {}
        for labelled, word, shown in levels:
            if labelled != shown:
                raise AssertionError(f"{label}: cell shows {shown} but its label says {labelled} {word}")
            counts[html.unescape(word)] = int(shown)
        counts[NOT_RECORDED_WORD] = int(entries.group(2) or 0)
        rows.append({"href": href, "label": label, "total": int(entries.group(1)), "counts": counts})
    return rows


def chart_bars(home_html: str) -> list[dict]:
    """The home chart's bars, in order: the label's link and text, the total and each non-zero count by its word."""
    figure = re.search(r'<figure class="chart chart-stacked">(.*?)</figure>', home_html, re.S).group(1)
    bars = []
    for label_html, numbers in re.findall(
            r'<li class="chart-item"><span class="chart-item-label">(.*?)</span>.*?<span class="chart-numbers">(.*?)</span></li>',
            figure, re.S):
        href, _, text = LINK.search(label_html).groups()
        total, _, parts = html.unescape(numbers).partition(": ")
        counted = {}
        for part in filter(None, parts.split(", ")):
            value, word = part.split(" ", 1)
            counted[word] = int(value)
        bars.append({"href": href, "label": html.unescape(text), "total": int(total.removesuffix(" entries")), "counts": counted})
    return bars


class HomeSectionsAndBarsTest(unittest.TestCase):
    """US3 See the whole picture: the home table grouped in the five sections, a stacked bar per table row of
    entries per level, each bar's numbers in text equal to the table's (D10)."""

    @classmethod
    def setUpClass(cls):
        site = load_site()
        cls.site = site
        cls.home = render_all(site)["index.html"]
        cls.rows = table_rows(cls.home)
        cls.bars = chart_bars(cls.home)

    def test_five_section_heading_rows_in_order(self):
        sections = SECTION_ROW.findall(self.home)
        self.assertEqual(len(sections), SECTION_COUNT)
        self.assertEqual([(section_id, html.unescape(title)) for section_id, title in sections],
                         [(section_id, title) for section_id, title, _ in CATEGORY_SECTIONS])

    def test_each_section_holds_its_categories_rows(self):
        bodies = re.findall(r'<tbody>\s*<tr class="section-row" id="s-([^"]+)">.*?</tr>(.*?)</tbody>', self.home, re.S)
        self.assertEqual([section_id for section_id, _ in bodies], [section_id for section_id, _, _ in CATEGORY_SECTIONS])
        for (section_id, body), (_, _, members) in zip(bodies, CATEGORY_SECTIONS):
            with self.subTest(section=section_id):
                hrefs = list(dict.fromkeys(row["href"] for row in table_rows(f'<table class="overview-table">{body}</table>')))
                self.assertEqual(hrefs, [category_page(category) for category in members])

    def test_every_category_has_a_table_row(self):
        hrefs = {row["href"] for row in self.rows}
        self.assertEqual(hrefs, {category_page(category_id) for category_id in CATEGORY_TITLES})

    def test_one_bar_per_table_row_in_the_same_order(self):
        counted_rows = [row for row in self.rows if row["counts"] is not None]
        self.assertEqual(len(self.bars), len(counted_rows))
        self.assertEqual([(bar["href"], bar["label"]) for bar in self.bars],
                         [(row["href"], row["label"]) for row in counted_rows])

    def test_each_bars_numbers_equal_the_table_rows_cells(self):
        counted_rows = [row for row in self.rows if row["counts"] is not None]
        for bar, row in zip(self.bars, counted_rows):
            with self.subTest(row=row["label"]):
                self.assertEqual(bar["total"], row["total"])
                self.assertEqual(bar["counts"], {word: count for word, count in row["counts"].items() if count})
                self.assertEqual(sum(bar["counts"].values()), bar["total"])

    def test_the_table_counts_every_level_of_the_legend(self):
        words = [LEGEND[level].word for level in LEGEND]
        for row in self.rows:
            if row["counts"] is None:
                continue
            with self.subTest(row=row["label"]):
                self.assertEqual(list(row["counts"])[:-1], words)

    def test_the_table_totals_are_the_entries_in_the_data(self):
        for row in self.rows:
            if row["counts"] is None:
                continue
            category_id = row["href"].removesuffix(".html")
            with self.subTest(row=row["label"]):
                self.assertEqual(row["total"], len(self.site.categories[category_id].get("entries", [])))


class SectionsCheckTest(unittest.TestCase):
    """US1, negative (§6 failure modes): a `CATEGORY_SECTIONS` naming an unknown category, or leaving one out, is a
    build error (D6)."""

    @classmethod
    def setUpClass(cls):
        cls.site = load_site()

    def errors_with(self, sections) -> list[str]:
        with mock.patch.object(sitedata, "CATEGORY_SECTIONS", sections):
            return [problem.message for problem in self.site.validate()
                    if problem.severity == "error" and problem.where == "sitedata.CATEGORY_SECTIONS"]

    def test_the_real_sections_pass(self):
        self.assertEqual(self.errors_with(CATEGORY_SECTIONS), [])

    def test_an_unknown_category_is_a_build_error(self):
        first_id, first_title, first_members = CATEGORY_SECTIONS[0]
        sections = ((first_id, first_title, first_members + ("no-such-category",)),) + CATEGORY_SECTIONS[1:]
        errors = self.errors_with(sections)
        self.assertEqual(len(errors), 1)
        self.assertIn("'no-such-category'", errors[0])

    def test_a_category_left_out_is_a_build_error(self):
        last_id, last_title, last_members = CATEGORY_SECTIONS[-1]
        left_out = last_members[-1]
        sections = CATEGORY_SECTIONS[:-1] + ((last_id, last_title, last_members[:-1]),)
        errors = self.errors_with(sections)
        self.assertEqual(len(errors), 1)
        self.assertIn(f"{left_out!r} is in 0 sections", errors[0])

    def test_a_category_in_two_sections_is_a_build_error(self):
        first_id, first_title, first_members = CATEGORY_SECTIONS[0]
        twice = CATEGORY_SECTIONS[1][2][0]
        sections = ((first_id, first_title, first_members + (twice,)),) + CATEGORY_SECTIONS[1:]
        errors = self.errors_with(sections)
        self.assertEqual(len(errors), 1)
        self.assertIn(f"{twice!r} is in 2 sections", errors[0])


if __name__ == "__main__":
    unittest.main()
