"""The home table counts blockchains per layer, one row for accounts and one for consensus, instead of once at
the better of the two (N7, the person's decision on review §5.1); other categories keep one row at their most
advanced layer. The rows are LEGEND-driven: one count column per legend level."""

import re
import unittest
from collections import Counter
from pathlib import Path

from pqsite import sitedata
from pqsite.render import PAGES
from pqsite.render.home import entry_level, layer_level
from pqsite.sitedata import LEGEND

ROOT = Path(__file__).resolve().parents[1]


class HomeLayerRowsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")
        cls.home = PAGES["home"](cls.site)["index.html"]

    def _row(self, heading_pattern: str) -> list[int]:
        match = re.search(rf'<tr><th scope="row">{heading_pattern}</th>(.*?)</tr>', self.home)
        self.assertIsNotNone(match, heading_pattern)
        return [int(number) for number in re.findall(r"<td[^>]*>(?:<strong>)?(\d+)", match.group(1))]

    def test_blockchains_have_one_row_per_layer(self):
        entries = self.site.categories["chains"]["entries"]
        for layer in ("accounts", "consensus"):
            cells = self._row(rf'<a href="chains.html">[^<]+</a>: {layer}')
            counts = Counter(layer_level(entry, layer) for entry in entries)
            self.assertEqual(cells, [len(entries)] + [counts[level] for level in LEGEND], layer)
        self.assertNotRegex(self.home, r'<th scope="row"><a href="chains.html">[^<]+</a></th>')

    def test_other_categories_keep_one_row_at_the_most_advanced_layer(self):
        entries = self.site.categories["bridges"]["entries"]
        cells = self._row(r'<a href="bridges.html">[^<]+</a>')
        counts = Counter(entry_level(entry) for entry in entries)
        self.assertEqual(cells, [len(entries)] + [counts[level] for level in LEGEND])

    def test_home_text_describes_the_per_layer_rule(self):
        self.assertIn("Blockchains are counted per layer: one row for accounts and one for consensus.", self.home)
        self.assertNotIn("better of accounts and consensus", self.home)


if __name__ == "__main__":
    unittest.main()
