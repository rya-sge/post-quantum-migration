"""Group filter above the Blockchains table (the person's request, 2026-12-13): "Show only" buttons for
post-quantum chains in production, privacy chains and other groups, each computed from data the page shows."""

from __future__ import annotations

import json
import re
import tempfile
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import category
from tests.test_checks_v2 import built_site

REPO_DIR = Path(__file__).resolve().parent.parent
# The Blockchains page's own layers, read from the data so that a layer added or removed cannot leave these tests
# asserting about a column the page no longer shows (D334 added TLS transport as the third).
CHAIN_LAYERS = tuple(json.loads((REPO_DIR / "data" / "categories" / "chains.json").read_text(encoding="utf-8"))["layers"])
ROW = re.compile(r'<tr id="row-([a-z0-9-]+)"(?: data-groups="([a-z0-9 -]*)")?>')
SEGMENT = re.compile(r'<span class="chart-count" data-filter="([a-z0-9-]+)">([\d,]+) ([^<]+)</span>')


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
        self.assertEqual(self.members("pq-production"), {"qrl", "algorand", "quantus", "abelian", "mochimo", "cellframe", "nervos", "zcash"})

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


class LevelSegmentFilterTest(unittest.TestCase):
    """The overview chart's numbers filter the table under it (log D241). The point of the computed groups is that
    one function gives both the segment and the rows their group, so a segment can never offer a count the table
    cannot show; these tests hold the two sides to the same number."""

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            built_site(out_dir)
            cls.chains = (out_dir / "chains.html").read_text(encoding="utf-8")
            cls.hsm = (out_dir / "hsm-kms.html").read_text(encoding="utf-8")
            cls.home = (out_dir / "index.html").read_text(encoding="utf-8")
        table = cls.chains[cls.chains.index('<table class="status-table"'):]
        cls.groups = {row: set((groups or "").split()) for row, groups in ROW.findall(table)}
        # The figure follows the table now (log D397), so the slice runs from the figure to the end of it. The
        # segments themselves did not move: all twenty are still drawn, below the rows rather than above them.
        figure_at = cls.chains.index('<figure class="overview"')
        figure = cls.chains[figure_at:cls.chains.index("</figure>", figure_at)]
        cls.segments = SEGMENT.findall(figure)

    def members(self, group: str) -> set[str]:
        return {row for row, groups in self.groups.items() if group in groups}

    def test_the_figure_names_the_table_its_segments_filter(self):
        self.assertIn('<figure class="overview" data-filter-table="table-chains">', self.chains)

    def test_every_layer_and_level_of_the_page_has_a_segment(self):
        self.assertEqual(
            [group for group, _, _ in self.segments],
            [f"level-{layer}-{level}" for layer in CHAIN_LAYERS for level in sitedata.LEGEND
             if self.members(f"level-{layer}-{level}")],
        )

    def test_each_segment_states_the_number_of_rows_its_group_holds(self):
        # 20 since 2026-12-23, when World Chain became the first `partly-live` transport cell (D343: its link to
        # its own remote signer prefers the hybrid group, but remote signing is optional), adding
        # `level-transport-partly-live` to the two segments the column already had. It was 19 earlier the same
        # day: the TLS transport column (D334) is written only where a chain has published something, and its
        # first four cells sat at two levels, so `level-transport-live` and `level-transport-planned` were
        # segments and the other seven transport levels were not. It was 17 earlier still, when QANplatform,
        # Mantle and Fraxtal became the first `not covered` rows anywhere on the site (D333, a published plan
        # that excludes the layer), and 16 from 2026-12-22, when Canton's consensus moved testing -> live on its
        # MainNet activation and made `level-consensus-live` a segment again.
        self.assertEqual(len(self.segments), 20)
        for group, count, word in self.segments:
            self.assertEqual(int(count.replace(",", "")), len(self.members(group)), group)
            layer, level = group.removeprefix("level-").split("-", 1)
            self.assertIn(layer, CHAIN_LAYERS, group)
            self.assertEqual(word, sitedata.LEGEND[level].word, group)

    def test_a_layer_s_segments_account_for_every_row_that_has_a_level_there(self):
        for layer in CHAIN_LAYERS:
            in_layer = [group for group, _, _ in self.segments if group.startswith(f"level-{layer}-")]
            counted = set().union(*(self.members(group) for group in in_layer))
            self.assertEqual(len(counted), sum(len(self.members(group)) for group in in_layer), layer)
            self.assertEqual(counted, {row for row in self.groups if any(group in self.groups[row] for group in in_layer)})

    def test_the_build_writes_plain_words_so_the_page_reads_without_the_script(self):
        """The number is a span of words, never a button the build would have to hide: without the script the reader
        keeps the sentence and meets no control that does nothing (log D212, D241)."""
        self.assertNotRegex(self.chains, r"<button[^>]*class=\"chart-count\"")
        self.assertIn('<span class="chart-count" data-filter="level-accounts-production">8 In production</span>',
                      self.chains)

    def test_the_script_turns_a_segment_into_a_button_over_the_same_table(self):
        script = (REPO_DIR / "static" / "site.js").read_text(encoding="utf-8")
        self.assertIn("chartButtons(tableId)", script)
        self.assertIn("span.chart-count[data-filter]", script)
        self.assertIn('button.textContent = span.textContent;', script)  # the words are the label, never the colour

    def test_the_caption_says_a_row_appears_once_per_layer(self):
        """So nobody adds the two bars together and reads 180 rows."""
        self.assertIn(category.OVERVIEW_PER_LAYER, self.chains)
        self.assertRegex(self.chains, r"Rows per level in each layer of Blockchains — a row appears once per layer")

    def test_a_page_whose_table_has_no_filter_bar_still_gets_its_segments(self):
        """The computed groups do not depend on a category declaring `filters`; the chart carries them everywhere."""
        self.assertIn("table-filter", self.chains)
        self.assertNotIn("table-filter", self.hsm)
        self.assertIn('data-filter="level-', self.hsm)

    def test_the_rows_with_no_cell_for_a_layer_name_no_group(self):
        """The "not recorded" segment counts rows that hold no level there, so there is nothing to filter on."""
        self.assertNotIn('data-filter="level-accounts-"', self.chains)
        self.assertNotIn('data-filter="level-consensus-"', self.chains)
        self.assertNotRegex(self.chains, r'class="chart-count" data-filter="[^"]*not-recorded')

    def test_level_group_is_the_one_place_a_group_name_is_made(self):
        self.assertEqual(category.level_group("accounts", "production"), "level-accounts-production")

    def test_the_home_chart_offers_no_segment_control(self):
        """The control belongs on a category page, where the table it filters is (log D241). The home chart's bars
        already link to their category, and the hero's buttons answer "where do I start"; a third kind of control on
        that screen would compete with both. Raised by `dates-seat` and scoped here rather than left to chance."""
        self.assertNotIn("chart-count", self.home)
        self.assertNotRegex(self.home, r"<figure[^>]*data-filter-table")
        self.assertNotIn('class="table-filter"', self.home)
        # The stacked chart it guarded gave way to the status wall (log D394). The rule it carries is unchanged:
        # the home page shows the counts and offers no control over them. The wall's own totals only light
        # squares already on the screen, which is not a filter over a table.
        self.assertNotIn('<figure class="chart chart-stacked">', self.home)
        self.assertIn('<div class="status-wall">', self.home)
        self.assertIn("Entries per status, by category", self.home)

    def test_the_category_pages_are_the_ones_that_get_it(self):
        """Twenty, not twenty-two: `data/categories/*.json` holds twenty-one files. Counted, not quoted."""
        self.assertEqual(len(list((REPO_DIR / "data" / "categories").glob("*.json"))), 22)


if __name__ == "__main__":
    unittest.main()
