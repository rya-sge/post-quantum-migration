"""Minimal tests for the privacy category (pq-roadmap-site-v3 D31, D32, P6 seat2): the privacy chains are
cross-links to their chains.html rows, never rows, and a broken cross-link is refused. Fuller tests come in P7."""

import copy
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render.category import render

REPO_DIR = Path(__file__).resolve().parents[1]
CROSS_LINKED_CHAINS = ("aztec", "zama", "zcash", "monero", "midnight", "aleo", "abelian")


def real_site() -> sitedata.Site:
    return sitedata.load(REPO_DIR / "data", REPO_DIR / "content", rank_file=REPO_DIR / "no-rank-file.json")


class PrivacyCategoryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.site = real_site()
        cls.privacy = cls.site.categories["privacy-protocols"]

    def test_layers_are_soundness_and_privacy(self):
        self.assertEqual(self.privacy["layers"], ["soundness", "privacy"])

    def test_cross_linked_chains_are_links_not_rows(self):
        row_ids = {entry["id"] for entry in self.privacy["entries"]}
        linked = [link["entry"] for link in self.privacy["see_also"]["links"]]
        self.assertEqual(sorted(linked), sorted(CROSS_LINKED_CHAINS))
        self.assertFalse(row_ids & set(CROSS_LINKED_CHAINS))
        page = render(self.site)["privacy-protocols.html"]
        for chain_id in CROSS_LINKED_CHAINS:
            self.assertIn(f'href="chains.html#row-{chain_id}"', page)
            self.assertRegex(render(self.site)["chains.html"], f'<tr id="row-{chain_id}"[ >]')

    def test_no_privacy_text_states_our_own_reading(self):
        for _, value in sitedata._walk(self.privacy):
            if isinstance(value, str):
                self.assertNotRegex(value.lower(), r"our reading|my reading|inference|computed")

    def test_broken_cross_link_is_an_error(self):
        site = copy.deepcopy(self.site)
        site.categories["privacy-protocols"]["see_also"]["links"].append({"category": "chains", "entry": "no-such-chain"})
        problems = [str(problem) for problem in site.validate() if problem.severity == "error"]
        self.assertTrue(any("no-such-chain" in problem for problem in problems), problems)


if __name__ == "__main__":
    unittest.main()
