"""Page tests for what the v2 site added (pq-roadmap-site-v2 §3.2, P2 seat3): the market-cap Rank column with and
without a rank file (#D5), the search list (#D3), row ids and sort values (#D4), tables ordered by name, the
contact note (#D15), the favicon links (#D20) and the site title in tab titles (#D13)."""

import copy
import html
import json
import posixpath
import re
import tempfile
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import PAGES
from pqsite.render.base import CONTACT_URL, SITE_NAME
from pqsite.render.category import CMC_ATTRIBUTION_URL
from pqsite.render.search import search_items
from pqsite.sitedata import CATEGORY_TITLES
from tests.test_sitedata import minimal_data_files, write_minimal_site

REPO_DIR = Path(__file__).resolve().parents[1]
FAVICON_FILES = ("favicon.ico", "favicon-48.png", "favicon-192.png")

TITLE_TAG = re.compile(r"<title>(.*?)</title>", re.S)
ID_ATTR = re.compile(r'\sid="([^"]+)"')
# A search item's link; the item carries the fields the ranked search matches on, in any order (pq-plan73#D65).
SEARCH_LINK = re.compile(r'<li [^>]*data-search-name="[^"]*"[^>]*><a href="([^"]+)">')
ROW_ID = re.compile(r'<tr id="row-([^"]+)"[ >]')
# The row heading may carry the words the "Filter rows" box matches after its sort value (pq-readability-hw-staking#D43).
NAME_SORT = re.compile(r'<th scope="row" data-sort="([^"]*)"[ >]')
# Every value cell carries its column heading for the phone cards before its sort value (pq-readability-hw-staking#D7).
LABELLED_SORT_CELL = re.compile(r'<td data-label="[^"]+" data-sort="([^"]*)">')
ICON_HREF = re.compile(r'<link rel="(?:icon|apple-touch-icon)"[^>]*href="([^"]+)"')


def render_all(site: sitedata.Site) -> dict[str, str]:
    pages: dict[str, str] = {}
    for render_group in PAGES.values():
        pages.update(render_group(site))
    return pages


def chains_table(chains_html: str) -> str:
    """The status table of a category page (the first table on it)."""
    start = chains_html.index('<table class="status-table"')
    return chains_html[start:chains_html.index("</table>", start)]


def resolve(page_path: str, href: str) -> tuple[str, str]:
    """A relative link from `page_path` as (output path from the site root, fragment)."""
    target, _, fragment = html.unescape(href).partition("#")
    return posixpath.normpath(posixpath.join(posixpath.dirname(page_path), target)), fragment


# --- the Rank column, on the fixture site -----------------------------------------------------


class RankColumnTest(unittest.TestCase):
    """With a fixture rank file the chains table is ranked; without one, it is by name (#D4, #D5)."""

    def render_chains(self, ranks: dict[str, int] | None) -> str:
        files = copy.deepcopy(minimal_data_files())
        entries = {entry["id"]: entry for entry in files["categories/chains.json"]["entries"]}
        with tempfile.TemporaryDirectory() as tmp:
            rank_file = Path(tmp) / "market-rank.json"  # never the real ~/.cache file
            if ranks is not None:
                entries["alpha"]["cmc_id"], entries["beta"]["cmc_id"] = 1001, 1002  # gamma has no cmc_id
                rank_file.write_text(json.dumps({"source": "CoinMarketCap", "as_of": "2026-12-10", "ranks": ranks}), encoding="utf-8")
            site = sitedata.load(*write_minimal_site(Path(tmp) / "site", files), rank_file=rank_file)
        self.assertFalse([problem for problem in site.load_problems if problem.severity == "error"])
        return render_all(site)["chains.html"]

    def test_with_a_rank_file_the_column_its_date_and_the_attribution_show(self):
        page = self.render_chains({"1001": 7, "1002": 3})
        table = chains_table(page)
        # pq-readability-hw-staking#D8 (log D149): the heading reads "Rank"; its source and date sit in a line above the table.
        self.assertIn('<th scope="col" data-sortable>Rank</th>', table)
        self.assertNotIn("CoinMarketCap", table)
        source_line = '<p class="rank-source">Rank: by market cap, CoinMarketCap, <time datetime="2026-12-10">'
        self.assertIn(source_line, page)
        self.assertLess(page.index(source_line), page.index('<table class="status-table"'))
        self.assertIn(f'href="{CMC_ATTRIBUTION_URL}"', page)
        self.assertIn("Data provided by CoinMarketCap.com", page)

    def test_with_a_rank_file_rows_are_in_rank_order_unranked_last(self):
        table = chains_table(self.render_chains({"1001": 7, "1002": 3}))
        self.assertEqual(ROW_ID.findall(table), ["beta", "alpha", "gamma"])
        self.assertIn('<td data-label="Rank" data-sort="3">3</td>', table)  # the card label (#D7), then the sort value
        self.assertIn("unranked", table)

    def test_without_a_rank_file_no_column_no_attribution_and_order_by_name(self):
        page = self.render_chains(None)
        self.assertNotIn("Market-cap rank", page)
        self.assertNotIn("CoinMarketCap", page)
        self.assertEqual(ROW_ID.findall(chains_table(page)), ["alpha", "beta", "gamma"])

    def test_only_the_chains_page_is_ranked(self):
        files = copy.deepcopy(minimal_data_files())
        files["categories/chains.json"]["entries"][0]["cmc_id"] = 1001
        with tempfile.TemporaryDirectory() as tmp:
            rank_file = Path(tmp) / "market-rank.json"
            rank_file.write_text(json.dumps({"source": "CoinMarketCap", "as_of": "2026-12-10", "ranks": {"1001": 1}}), encoding="utf-8")
            pages = render_all(sitedata.load(*write_minimal_site(Path(tmp) / "site", files), rank_file=rank_file))
        for path, page in pages.items():
            if path != "chains.html":
                with self.subTest(path=path):
                    self.assertNotIn("Data provided by CoinMarketCap.com", page)


# --- the real site ----------------------------------------------------------------------------


class RealSiteCase(unittest.TestCase):
    """The site built from the repository's data, unranked (no rank file), rendered once in memory."""

    site: sitedata.Site
    pages: dict[str, str]

    @classmethod
    def setUpClass(cls) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cls.site = sitedata.load(REPO_DIR / "data", REPO_DIR / "content", rank_file=Path(tmp) / "absent.json")
        cls.pages = render_all(cls.site)

    def ids_on(self, path: str) -> set[str]:
        return set(ID_ATTR.findall(self.pages[path]))


class SearchListTest(RealSiteCase):
    def search_links(self) -> list[str]:
        page = self.pages["search.html"]
        return SEARCH_LINK.findall(page[page.index('<ul id="search-list"'):])

    def test_the_list_holds_one_item_per_thing_on_the_site(self):
        site = self.site
        category_gaps = sum(len(category.get("gaps", [])) for category in site.categories.values())
        entities = sum(len(category.get("entries", [])) for category in site.categories.values())
        expected = (entities + len(site.algorithms) + len(site.terms) + len(site.lessons)
                    + category_gaps + len(site.gaps) + len(site.guidance) + len(site.timeline)
                    + len(site.node_upgrades_newest_first()))
        self.assertEqual(len(self.search_links()), expected)
        self.assertEqual(len(search_items(site)), expected)

    def test_every_entity_algorithm_term_lesson_guidance_item_and_event_has_its_link(self):
        targets = {resolve("search.html", href) for href in self.search_links()}
        expected = set()
        for category_id in CATEGORY_TITLES:
            for entry in (self.site.categories.get(category_id) or {}).get("entries", []):
                expected.add((f"{category_id}.html", f"row-{entry['id']}"))
        expected |= {(f"algorithms/{algo_id}.html", "") for algo_id in self.site.algorithms}
        expected |= {("terms.html", term_id) for term_id in self.site.terms}
        expected |= {(f"learn/{lesson['slug']}.html", "") for lesson in self.site.lessons}
        expected |= {("guidance.html", f"g-{item['id']}") for item in self.site.guidance}
        # D36 timeline periods: events before 2025 are grouped by year (y-YYYY), later ones by month (m-YYYY-MM).
        dates = [str(event.get("date", "")) for event in self.site.timeline]
        expected |= {("timeline.html", f"y-{d[:4]}" if d < "2025" else f"m-{d[:7]}") for d in dates}
        expected |= {("gaps.html", f"g-{category_id}") for category_id, category in self.site.categories.items() if category.get("gaps")}
        if self.site.gaps:
            expected.add(("gaps.html", "cross-category"))
        self.assertEqual(expected - targets, set())

    def test_every_link_reaches_a_page_and_an_anchor_that_exist(self):
        for href in self.search_links():
            path, fragment = resolve("search.html", href)
            with self.subTest(href=href):
                self.assertIn(path, self.pages)
                if fragment:
                    self.assertIn(fragment, self.ids_on(path))


class StatusTableTest(RealSiteCase):
    def test_every_row_has_its_entry_id_and_sort_values(self):
        for category_id, category in self.site.categories.items():
            table = chains_table(self.pages[f"{category_id}.html"])
            with self.subTest(category=category_id):
                self.assertEqual(sorted(ROW_ID.findall(table)), sorted(entry["id"] for entry in category["entries"]))
                rows = table.split("<tr id=")[1:]
                for row in rows:
                    self.assertRegex(row, r'<th scope="row" data-sort="[^"]+"[ >]')
                    layer_cells = LABELLED_SORT_CELL.findall(row)
                    self.assertGreaterEqual(len(layer_cells), len(category["layers"]) + 1)  # layers + milestone

    def test_sortable_headings_are_marked(self):
        """`Next milestone` also carries `in-panel`, the class the list view folds on (log D398), so the test asks
        for `data-sortable` on the heading rather than for one exact spelling of the whole tag."""
        for category_id in self.site.categories:
            table = chains_table(self.pages[f"{category_id}.html"])
            with self.subTest(category=category_id):
                self.assertIn('<th scope="col" data-sortable>Name</th>', table)
                milestone = re.search(r'<th scope="col"([^>]*)>Next milestone</th>', table)
                self.assertIsNotNone(milestone, "no Next milestone heading")
                self.assertIn("data-sortable", milestone.group(1))

    def test_unranked_tables_are_ordered_by_name(self):
        for category_id, category in self.site.categories.items():
            table = chains_table(self.pages[f"{category_id}.html"])
            with self.subTest(category=category_id):
                names = NAME_SORT.findall(table)
                self.assertEqual(len(names), len(category["entries"]))
                self.assertEqual(names, sorted(names))


class LayoutTest(RealSiteCase):
    def test_the_contact_note_is_in_every_footer_and_on_about(self):
        note = f'<p class="contact-note">Something missing or wrong? Tell me on X: <a href="{CONTACT_URL}"'
        for path, page in self.pages.items():
            with self.subTest(path=path):
                footer = page[page.rindex("<footer"):]
                self.assertIn(note, footer)
        about = self.pages["about.html"]
        self.assertIn(note, about[: about.rindex("<footer")])

    def test_every_page_links_the_favicons_and_they_exist(self):
        for path, page in self.pages.items():
            with self.subTest(path=path):
                linked = {resolve(path, href)[0] for href in ICON_HREF.findall(page)}
                self.assertEqual(linked, set(FAVICON_FILES))
        for name in FAVICON_FILES:
            self.assertTrue((REPO_DIR / "static" / name).is_file(), name)

    def test_the_site_title_appears_once_in_every_tab_title(self):
        for path, page in self.pages.items():
            with self.subTest(path=path):
                titles = TITLE_TAG.findall(page)
                self.assertEqual(len(titles), 1)
                self.assertEqual(html.unescape(titles[0]).count(SITE_NAME), 1)


if __name__ == "__main__":
    unittest.main()
