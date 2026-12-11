"""Tests of the v2.1 About additions (the person's requests, 2026-12-11): the "What this site is" statement
(the site gathers sources and adds no hypotheses of its own), its pointer on the home page, and the author's
other project, CryptoAlertHack, rendered as an external link with the new-tab arrow and hidden text (D6)."""

import copy
import tempfile
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import PAGES
from pqsite.render.base import NEW_TAB_MARK
from tests.test_sitedata import minimal_data_files, write_minimal_site


class AboutV21Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            site = sitedata.load(*write_minimal_site(Path(tmp), copy.deepcopy(minimal_data_files())))
        cls.pages: dict[str, str] = {}
        for render_group in PAGES.values():
            cls.pages.update(render_group(site))

    def test_about_states_the_site_adds_no_hypotheses(self):
        about = self.pages["about.html"]
        self.assertIn('<h2 id="what-this-site-is">What this site is</h2>', about)
        self.assertIn("It does not put forward assumptions or hypotheses of its own.", about)
        self.assertLess(about.index('id="what-this-site-is"'), about.index('id="legend"'))

    def test_home_points_to_the_statement(self):
        home = self.pages["index.html"]
        self.assertIn("adds no hypotheses of its own", home)
        self.assertIn('href="about.html#what-this-site-is"', home)

    def test_about_lists_cryptoalerthack_as_an_external_link(self):
        about = self.pages["about.html"]
        self.assertIn("<h3>Other projects</h3>", about)
        start = about.index('href="https://t.me/CryptoAlertHack"')
        item = about[start : about.index("</li>", start)]
        self.assertIn("CryptoAlertHack (Telegram)", item)
        self.assertIn(NEW_TAB_MARK, item)
        self.assertIn("stablecoin depegs and large liquidations", item)

    def test_footer_does_not_carry_the_other_project(self):
        home = self.pages["index.html"]
        self.assertNotIn("t.me/CryptoAlertHack", home)


if __name__ == "__main__":
    unittest.main()
