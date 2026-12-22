"""The Bitcoin layers page (log D117, plan pq-tracker-coverage D5): registered, in the navigation right after
Blockchains and in the home counts, its two columns shown, its rows linked to their Blockchains rows both ways, and
its URL in the sitemap. Built in memory from the repository's data, as the other render tests do."""

from __future__ import annotations

import json
import re
import unittest
import xml.etree.ElementTree as ElementTree
from pathlib import Path

from pqsite import sitedata
from pqsite.render import PAGES, category, home
from pqsite.render.base import STATUS_NAV
from pqsite.render.category import LAYER_LABELS
from pqsite.render.sitemap import SITE_URL, sitemap_xml

ROOT = Path(__file__).resolve().parents[1]
CATEGORY_ID = "bitcoin-layers"
PAGE = f"{CATEGORY_ID}.html"
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
# The layers that are also chains, so that they have a Blockchains row to link. RGB does not: it is client-side
# validation, with no accounts and no consensus of its own, which is what the Blockchains page records.
LAYERS_THAT_ARE_CHAINS = ("lightning", "liquid", "rootstock", "stacks")


def row_html(page_html: str, row_id: str) -> str:
    """The HTML of one table row of a category page, `<tr id="row-…">` to its `</tr>`."""
    match = re.search(rf'<tr id="row-{re.escape(row_id)}"[^>]*>.*?</tr>', page_html, re.DOTALL)
    return match.group(0) if match else ""


class BitcoinLayersPageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")
        cls.data = json.loads((ROOT / "data" / "categories" / PAGE.replace(".html", ".json")).read_text(encoding="utf-8"))
        cls.pages = category.render(cls.site)
        cls.page = cls.pages.get(PAGE, "")

    def test_registered_and_rendered(self):
        self.assertIn(CATEGORY_ID, sitedata.CATEGORY_TITLES)
        self.assertEqual(sitedata.REFERENCE_PREFIXES[CATEGORY_ID], "BL")
        self.assertIn(CATEGORY_ID, self.site.categories)
        self.assertIn(PAGE, self.pages)
        self.assertIn(f"<h1>{sitedata.CATEGORY_TITLES[CATEGORY_ID]}</h1>", self.page)
        for entry in self.data["entries"]:
            with self.subTest(row=entry["id"]):
                self.assertTrue(row_html(self.page, entry["id"]), "row missing from the table")

    def test_in_the_navigation_right_after_blockchains(self):
        targets = [target for target, _label in STATUS_NAV]
        self.assertEqual(targets.index(PAGE), targets.index("chains.html") + 1)
        nav_links = re.findall(r'<li><a href="([^"]+)"[^>]*>', self.pages["chains.html"])
        self.assertIn(PAGE, nav_links)
        self.assertEqual(nav_links[nav_links.index("chains.html") + 1], PAGE)

    def test_counted_on_the_home_page(self):
        overview = home.render(self.site)["index.html"]
        # the entries cell carries the data-label its phone card needs (pq-plan73#D47)
        row = re.search(rf'<tr><th scope="row"><a href="{PAGE}">[^<]*</a></th><td[^>]*>(\d+)', overview)
        self.assertIsNotNone(row, "no overview row for the page")
        self.assertEqual(int(row.group(1)), len(self.data["entries"]))
        # 6 since 2026-12-22: Trustless Bitcoin Vaults, which has no Blockchains row of its own either.
        self.assertEqual(len(self.data["entries"]), 6)

    def test_the_table_shows_its_two_columns(self):
        self.assertEqual(len(self.data["layers"]), 2)
        head = re.search(r"<thead>.*?</thead>", self.page, re.DOTALL).group(0)
        for layer in self.data["layers"]:
            with self.subTest(layer=layer):
                self.assertIn(layer, LAYER_LABELS)
                self.assertIn(f">{LAYER_LABELS[layer]}</th>", head)

    def test_rows_link_their_blockchains_rows_both_ways(self):
        chains_page = self.pages["chains.html"]
        chain_rows = {entry["id"]: entry for entry in self.site.categories["chains"]["entries"]}
        links = [(entry["id"], item["id"]) for entry in self.data["entries"]
                 for item in entry.get("see_also", []) if item.get("category") == "chains"]
        self.assertEqual(sorted(layer_id for layer_id, _ in links), sorted(LAYERS_THAT_ARE_CHAINS),
                         "every layer that is also a chain links its Blockchains row, and only those")
        for layer_id, chain_id in links:
            with self.subTest(row=layer_id, chain=chain_id):
                self.assertIn(chain_id, chain_rows, "the link resolves to a Blockchains row")
                self.assertIn({"category": CATEGORY_ID, "id": layer_id}, chain_rows[chain_id].get("see_also", []))
                self.assertIn(f'href="chains.html#row-{chain_id}"', row_html(self.page, layer_id))
                self.assertIn(f'href="{PAGE}#row-{layer_id}"', row_html(chains_page, chain_id))

    def test_in_the_sitemap_with_its_as_of(self):
        built = [relative for render_group in PAGES.values() for relative in render_group(self.site)]
        tree = ElementTree.fromstring(sitemap_xml(self.site, built))
        urls = {url.find("s:loc", NS).text: url.find("s:lastmod", NS) for url in tree.findall("s:url", NS)}
        self.assertIn(SITE_URL + PAGE, urls)
        newest = max([self.data["as_of"]] + [entry["as_of"] for entry in self.data["entries"]])
        self.assertIsNotNone(urls[SITE_URL + PAGE])
        self.assertEqual(urls[SITE_URL + PAGE].text, newest)


if __name__ == "__main__":
    unittest.main()
