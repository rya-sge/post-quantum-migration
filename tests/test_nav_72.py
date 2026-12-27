"""Navigation and the home page (plan pq-readability-nav #72: US1, US2, US3; D6, D7, D8, D10).

The breadcrumb and "In this section" line on the 22 category pages, the home page grouped in the six sections with
one stacked bar per table row, and the sections the header is built from. The site is loaded and rendered once, with
no rank file; every count is read from the rendered table, never typed here.

**The header itself moved.** The person removed the Categories menu in pq-plan73#D59 and the header was rebuilt
around five section tabs, so the four tests here that read the old menu's markup described a header that no longer
exists. T20 of plan #73 rewrote each of them against the new bar, in `tests/test_header_nav_73.py`, whose docstring
maps the old promise to the new test; they are gone from here rather than left skipped. What stays is what the new
tabs are still built from: the five sections, their members, and `STATUS_NAV`'s order.
"""

from __future__ import annotations

import html
import re
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

from pqsite import sitedata
from pqsite.render import PAGES
from pqsite.render.base import STATUS_NAV
from pqsite.sitedata import CATEGORY_SECTIONS, CATEGORY_TITLES, CHAIN_PAGES, LEGEND, MENU_PAGES_IN_SECTIONS

ROOT = Path(__file__).resolve().parents[1]
# Fixed by the plan (§3 Navigation, pq-readability-nav#D6): the sections holding the categories. The sixth section,
# Transport & edge, arrived with the CDN & edge category: a CDN row says what a connection is protected by and not
# what a key is, so it is not a member of any of the five.
SECTION_COUNT = 6
CATEGORY_COUNT = 22
NOT_RECORDED_WORD = "not recorded"
# Pages the header lists in a section beside its categories, each after the category it follows (pq-plan73#D48):
# today Node upgrades, third in Networks (the person, 2026-12-16: Blockchains, Bitcoin layers, Node upgrades). Such
# a page carries the same breadcrumb as a category page and never the "In this section" line.
#
# The dedicated chain pages carry the same breadcrumb for the same reason (D381, D383): each one sits in the
# Networks section, under the Blockchains row it is built from, and a reader who followed the link from that row
# needs the trail back. They are not in the menu — ten chain links would double the Networks column — so they are
# named here beside the menu pages rather than read from `MENU_PAGES_IN_SECTIONS`.
MENU_PAGE_PATHS = frozenset(menu_page.page_path for menu_page in MENU_PAGES_IN_SECTIONS) | frozenset(CHAIN_PAGES.values())

LINK = re.compile(r'<a href="([^"]+)"([^>]*)>(.*?)</a>', re.S)
BREADCRUMB = re.compile(r'<nav class="breadcrumb" aria-label="Breadcrumb"><ol>(.*?)</ol></nav>', re.S)
SIBLINGS = re.compile(r'<p class="section-siblings">In this section: (.*?)</p>', re.S)
# The band is a `<td>` under a `counts-` id, and the `<tbody>` it opens is named for it (log D412). It was a
# `<th scope="rowgroup">` under an `s-` id, which axe reported as `th-has-data-cells` and which collided with the
# status wall's own `s-` ids. The breadcrumbs still point at `s-`, which is now the wall's section.
SECTION_ROW = re.compile(r'<tr class="section-row"><td colspan="\d+" id="counts-([^"]+)">(.*?)</td></tr>')


def load_site() -> sitedata.Site:
    return sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")


def render_all(site: sitedata.Site) -> dict[str, str]:
    pages: dict[str, str] = {}
    for render_group in PAGES.values():
        pages.update(render_group(site))
    return pages


def category_page(category_id: str) -> str:
    return f"{category_id}.html"


class SectionsBehindTheHeaderTest(unittest.TestCase):
    """US1 Find a category, the part that outlived the Categories menu: the six sections, their 22 categories and
    the order `STATUS_NAV` gives them.

    The header's own markup is tested in `tests/test_header_nav_73.py` (pq-plan73#D59-#D62). These four read
    `CATEGORY_SECTIONS` and `STATUS_NAV`, which the section tabs are built from, so they guard the tabs' membership
    and order whatever the header's markup becomes."""

    def test_the_plan_fixes_the_categories_in_6_sections(self):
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

    def test_the_sections_are_the_six_in_order(self):
        # §3 Navigation, D6: the section ids, labels and members, in this order.
        expected = (
            ("networks", "Networks", ("chains", "bitcoin-layers", "rollup-proofs", "permissioned-ledgers", "privacy-protocols")),
            ("cross-chain", "Cross-chain & data", ("bridges", "oracles")),
            ("assets", "Assets & staking", ("stablecoins", "wrapped-assets", "staking", "staking-providers")),
            ("wallets", "Wallets", ("hardware-wallets", "software-wallets", "smart-wallets", "passkey-authenticators")),
            ("custody-keys", "Custody, keys & exchanges", ("custody", "mpc-wallets", "hsm-kms", "software-kms", "enclaves", "exchanges")),
            ("transport", "Transport & edge", ("cdn",)),
        )
        self.assertEqual(CATEGORY_SECTIONS, expected)

    def test_status_nav_lists_the_categories_in_category_titles_order_then_guidance_and_timeline(self):
        expected = tuple((category_page(category_id), title) for category_id, title in CATEGORY_TITLES.items())
        expected += (("guidance.html", "Guidance"), ("timeline.html", "Timeline"))
        self.assertEqual(STATUS_NAV, expected)


class BreadcrumbTest(unittest.TestCase):
    """US2 Know where I am: on each of the 22 category pages a `<nav aria-label="Breadcrumb">` with an `<ol>`,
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

    def test_all_20_category_pages_are_rendered(self):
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
        """`index.html#s-x` lands on the status wall's section, which is above the fold. The counts table's own
        band is `counts-x`, so the two no longer share an id (log D412); both have to exist."""
        wall_ids = set(re.findall(r'<section class="wall-section" id="s-([^"]+)">', self.pages["index.html"]))
        for section_id, _, _, category_id, _ in self.category_pages():
            with self.subTest(category=category_id):
                self.assertIn(section_id, wall_ids)
                self.assertIn(section_id, self.home_section_ids)

    def test_the_last_crumb_alone_has_aria_current(self):
        for _, _, _, category_id, page_html in self.category_pages():
            with self.subTest(category=category_id):
                links = LINK.findall(BREADCRUMB.search(page_html).group(1))
                self.assertEqual(['aria-current="page"' in attributes for _, attributes, _ in links], [False, False, True])

    def test_in_this_section_links_every_other_category_of_the_section_and_not_the_page(self):
        """The only category of its section gets no line at all, which is what `base.section_siblings` promises:
        a line reading "In this section:" and then nothing would say less than no line."""
        for _, _, members, category_id, page_html in self.category_pages():
            with self.subTest(category=category_id):
                lines = SIBLINGS.findall(page_html)
                siblings = [category_page(other) for other in members if other != category_id]
                self.assertEqual(len(lines), 1 if siblings else 0)
                if not siblings:
                    self.assertNotIn('<p class="section-siblings">', page_html)
                    continue
                linked = [href for href, _, _ in LINK.findall(lines[0])]
                self.assertEqual(linked, siblings)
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


def wall_rows(home_html: str) -> list[dict]:
    """The status wall's rows, in order: the name's link, the squares' total, and each level's count by its word.

    This read the home page's stacked chart until the wall replaced it (log D394). The guarantee is the one the
    chart carried and is worth no less here: the figure above the table says what the table says. One square is
    one entry, so the squares are counted rather than a number being read out of a label."""
    wall = re.search(r'<div class="status-wall">(.*)', home_html, re.S).group(1)
    rows = []
    for row_html in re.findall(r'<div class="wall-row">(.*?)</div>', wall, re.S):
        href = LINK.search(row_html).group(1)
        counted = Counter(sitedata.LEGEND[level].word
                          for level in re.findall(r'class="tile tile-([a-z-]+)"', row_html)
                          if level in sitedata.LEGEND)
        rows.append({"href": href, "total": sum(counted.values()), "counts": dict(counted)})
    return rows


class HomeSectionsAndBarsTest(unittest.TestCase):
    """US3 See the whole picture: the home table grouped in the five sections, and one wall row per table row,
    its squares per level equal to the table's numbers (D10; the wall replaced the stacked chart, log D394)."""

    @classmethod
    def setUpClass(cls):
        site = load_site()
        cls.site = site
        cls.home = render_all(site)["index.html"]
        cls.rows = table_rows(cls.home)
        cls.wall = wall_rows(cls.home)

    def test_one_section_heading_row_per_section_in_order(self):
        sections = SECTION_ROW.findall(self.home)
        self.assertEqual(len(sections), SECTION_COUNT)
        self.assertEqual([(section_id, html.unescape(title)) for section_id, title in sections],
                         [(section_id, title) for section_id, title, _ in CATEGORY_SECTIONS])

    def test_each_section_holds_its_categories_rows(self):
        bodies = re.findall(r'<tbody aria-labelledby="counts-([^"]+)">\s*<tr class="section-row">.*?</tr>(.*?)</tbody>',
                            self.home, re.S)
        self.assertEqual([section_id for section_id, _ in bodies], [section_id for section_id, _, _ in CATEGORY_SECTIONS])
        for (section_id, body), (_, _, members) in zip(bodies, CATEGORY_SECTIONS):
            with self.subTest(section=section_id):
                hrefs = list(dict.fromkeys(row["href"] for row in table_rows(f'<table class="overview-table">{body}</table>')))
                self.assertEqual(hrefs, [category_page(category) for category in members])

    def test_every_category_has_a_table_row(self):
        hrefs = {row["href"] for row in self.rows}
        self.assertEqual(hrefs, {category_page(category_id) for category_id in CATEGORY_TITLES})

    def test_one_wall_row_per_table_row_in_the_same_order(self):
        counted_rows = [row for row in self.rows if row["counts"] is not None]
        self.assertEqual(len(self.wall), len(counted_rows))
        self.assertEqual([row["href"] for row in self.wall], [row["href"] for row in counted_rows])

    def test_each_wall_rows_squares_equal_the_table_rows_cells(self):
        counted_rows = [row for row in self.rows if row["counts"] is not None]
        for wall_row, row in zip(self.wall, counted_rows):
            with self.subTest(row=row["label"]):
                self.assertEqual(wall_row["total"], row["total"])
                self.assertEqual(wall_row["counts"], {word: count for word, count in row["counts"].items() if count})
                self.assertEqual(sum(wall_row["counts"].values()), wall_row["total"])

    def test_the_home_page_draws_no_stacked_chart(self):
        """The wall carries this now (log D394). Were the chart to come back beside it, the page would state the
        same counts twice and the two could drift."""
        self.assertNotIn('<figure class="chart chart-stacked">', self.home)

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
