"""The note that levels can be hard to tell apart, and for providers that levels and placement may differ from
their own view (the person, 2026-12-11): About carries both notes under the legend, every category page links to
the general note, and every provider category (`"provider": true`) shows the provider note."""

import copy
import tempfile
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import PAGES
from tests.test_sitedata import minimal_data_files, write_minimal_site

ROOT = Path(__file__).resolve().parents[1]


def render(data_files):
    with tempfile.TemporaryDirectory() as tmp:
        site = sitedata.load(*write_minimal_site(Path(tmp), data_files))
    pages = {}
    for group in PAGES.values():
        pages.update(group(site))
    return pages


class LevelsNoteTest(unittest.TestCase):
    def test_about_has_both_notes_right_after_the_legend(self):
        about = render(copy.deepcopy(minimal_data_files()))["about.html"]
        legend, general, providers = about.index('id="legend"'), about.index('id="levels-note"'), about.index('id="providers-note"')
        # The "On this page" list gives every heading an id (pq-plan73#D82), so match the heading's words, not its tag.
        sources = about.index(">Sources</h2>")
        self.assertLess(legend, general)
        self.assertLess(general, providers)
        self.assertLess(providers, sources)
        self.assertIn('href="#contact"', about[providers:sources])

    def test_every_category_page_links_the_general_note(self):
        site = sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")
        pages = PAGES["category"](site)
        self.assertTrue(pages)
        for path in pages:
            with self.subTest(path=path):
                self.assertIn("about.html#levels-note", pages[path])

    def test_the_provider_note_follows_the_flag(self):
        files = copy.deepcopy(minimal_data_files())
        self.assertNotIn('class="provider-note"', render(files)["chains.html"])
        files["categories/chains.json"]["provider"] = True
        self.assertIn('class="provider-note"', render(files)["chains.html"])

    def test_wallet_and_custody_categories_are_flagged_as_providers(self):
        site = sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")
        for category_id in ("software-wallets", "hardware-wallets", "smart-wallets", "custody"):
            with self.subTest(category=category_id):
                self.assertIs(site.categories[category_id].get("provider"), True)


if __name__ == "__main__":
    unittest.main()


class OtherTrackersTest(unittest.TestCase):
    """About lists other trackers, not as sources (pq-roadmap-site-v3#D57)."""

    def test_about_has_other_trackers_with_external_links(self):
        from pqsite.render.base import external_link
        from pqsite.render.static_pages import OTHER_TRACKERS
        site = sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")
        about = PAGES["static"](site)["about.html"]
        self.assertIn('<h2 id="other-trackers">Other trackers</h2>', about)
        self.assertIn("They are not used as sources here.", about)
        urls = [url for url, _, _ in OTHER_TRACKERS]
        self.assertIn("https://defillama.com/quantum-readiness", urls)
        self.assertIn("https://www.certik.com/post-quantum/migration", urls)
        for url, label, _ in OTHER_TRACKERS:
            self.assertIn(external_link(url, label), about)
        # The home page no longer points to them: the maintainer's ruling of 27 Dec 2026 (D444).
        home = PAGES["home"](site)["index.html"]
        self.assertNotIn('about.html#other-trackers', home)
        self.assertNotIn("Other sites track the same migration", home)


class LevelCriteriaTest(unittest.TestCase):
    """About explains how each level is assigned (pq-roadmap-site-v3#D56)."""

    def test_about_has_the_criteria_section(self):
        site = sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")
        about = PAGES["static"](site)["about.html"]
        self.assertIn('<h3 id="criteria">How levels are assigned</h3>', about)
        section = about.split('id="criteria"', 1)[1].split('id="providers-note"', 1)[0]
        for word in ("In production", "Live (announced)", "Partly live", "Testing", "Planned", "Research", "None (searched date)", "Not covered", "n/a"):
            self.assertIn(f"<strong>{word}</strong>", section)
        self.assertIn("blockchains are counted per\nlayer instead, one line for accounts and one for consensus", section)
        self.assertNotIn("better of", section)
        # The 12 Dec chain refinement and the search-date rule (N7).
        self.assertIn("a feature flag or released tools alone give live (announced)", section)
        self.assertIn("running mainnet of a chain that is post-quantum by design", section)
        self.assertIn("date is the date of its last search", section)
        self.assertLess(about.index('id="legend"'), about.index('id="criteria"'))
