"""Group filter above the Blockchains table (the person's request, 2026-12-13): "Show only" buttons for
post-quantum chains in production, privacy chains and other groups, each computed from data the page shows."""

from __future__ import annotations

import re
import tempfile
import unittest
from pathlib import Path

from pqsite import sitedata
from tests.test_checks_v2 import built_site

REPO_DIR = Path(__file__).resolve().parent.parent
ROW = re.compile(r'<tr id="row-([a-z0-9-]+)"(?: data-groups="([a-z0-9 -]*)")?>')


class TableFilterTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            built_site(out_dir)
            cls.chains = (out_dir / "chains.html").read_text(encoding="utf-8")
            cls.hsm = (out_dir / "hsm-kms.html").read_text(encoding="utf-8")
            cls.privacy = (out_dir / "privacy.html").read_text(encoding="utf-8")
        table = cls.chains[cls.chains.index('<table class="status-table"'):]
        cls.groups = {row: set((groups or "").split()) for row, groups in ROW.findall(table)}

    def members(self, group: str) -> set[str]:
        return {row for row, groups in self.groups.items() if group in groups}

    def test_bar_is_hidden_until_the_script_runs_and_points_at_its_table(self):
        self.assertIn('<div class="table-filter" data-filter-table="table-chains" hidden>', self.chains)
        self.assertIn('<table class="status-table" id="table-chains">', self.chains)
        self.assertIn('data-filter="" aria-pressed="true">All (', self.chains)

    def test_every_offered_group_has_a_button_with_its_count(self):
        for group in sitedata.TABLE_FILTERS:
            count = len(self.members(group))
            self.assertGreater(count, 0, group)
            self.assertRegex(self.chains, rf'data-filter="{group}" aria-pressed="false">[^<]+ \({count}\)</button>')

    def test_production_group_is_the_accounts_in_production(self):
        self.assertEqual(self.members("pq-production"), {"qrl", "algorand", "quantus", "abelian", "mochimo", "cellframe", "nervos"})

    def test_privacy_group_is_the_chains_the_privacy_page_links(self):
        self.assertEqual(
            self.members("privacy"), {"aztec", "zama", "zcash", "monero", "midnight", "aleo", "abelian"}
        )

    def test_layer2_and_pow_groups(self):
        self.assertIn("base", self.members("layer2"))
        self.assertIn("stacks", self.members("layer2"))
        self.assertNotIn("ethereum", self.members("layer2"))
        self.assertTrue({"bitcoin", "monero", "qrl", "abelian"} <= self.members("pow"))
        self.assertNotIn("ethereum", self.members("pow"))

    def test_top10_rows_have_a_rank_of_ten_or_less(self):
        ranked = re.findall(r'<tr id="row-([a-z0-9-]+)"[^>]*><td data-sort="(\d*)">', self.chains)
        for row, rank in ranked:
            self.assertEqual(row in self.members("top10"), rank != "" and int(rank) <= 10, row)

    def test_pages_without_filters_have_no_bar(self):
        self.assertNotIn("table-filter", self.hsm)

    def test_privacy_page_explains_the_address_and_no_storage(self):
        self.assertIn("#show-privacy", self.privacy)

    def test_unknown_filter_is_a_validation_error(self):
        site = sitedata.load(REPO_DIR / "data", REPO_DIR / "content", rank_file=REPO_DIR / "no-rank-file.json")
        site.categories["chains"]["filters"] = ["privacy", "made-up"]
        messages = [problem.message for problem in site.validate() if "filter" in problem.message]
        self.assertTrue(any("'made-up'" in message for message in messages), messages)

    def test_script_handles_the_filter_and_stores_nothing(self):
        script = (REPO_DIR / "static" / "site.js").read_text(encoding="utf-8")
        self.assertIn("setUpFilters();", script)
        self.assertIn('"#show-"', script)
        self.assertNotRegex(script, r"localStorage|sessionStorage|document\.cookie")


if __name__ == "__main__":
    unittest.main()
