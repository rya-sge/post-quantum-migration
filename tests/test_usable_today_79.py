"""The improvement report's views (pq-improvement-report#D5, D6, D10, D13, D25, D26, D27, D29, D30, D31, D39, D41):
the `via` tag on a Blockchains Accounts cell, the Usable today answer derived from it, the "Checked" line under every
row's name, the "Sort by" control, the top-ten list folded under the table, the About legend and the eleventh Old keys
label."""

from __future__ import annotations

import re
from pathlib import Path
import unittest

from pqsite import sitedata
from pqsite.render import category as category_page
from pqsite.render.base import PageContext
from pqsite.sitedata import ACCOUNTS_VIA, LEGACY_KEYS_LABELS, LEGEND
from tests.test_charts_72 import FIXTURE_RANK_FILE, NO_RANK_FILE, category_pages

CHAINS_WHERE = "categories/chains.json#x"
ROW = re.compile(r'<tr id="row-(?P<id>[\w-]+)"[^>]*>(?P<row>.*?)</tr>', re.S)


def _site() -> sitedata.Site:
    return sitedata.Site(categories={}, refs={}, terms={}, algorithms={}, timeline=[], guidance=[], gaps=[],
                         lessons=[], snapshot="")


def _entry(cell: dict, layer: str = "accounts") -> dict:
    return {"id": "x", "name": "X", "as_of": "2026-12-28", "layers": {layer: cell}}


def _via_problems(cell: dict, where: str = CHAINS_WHERE, layer: str = "accounts") -> list[str]:
    found = sitedata._check_entry(_entry(cell, layer), ["accounts", "consensus"], where, _site())
    return [problem.message for problem in found if problem.severity == "error" and "via" in problem.message]


class ViaFieldTest(unittest.TestCase):
    """plan#D5, D25, D39: `via` is `contracts` or `backup`, on a Blockchains Accounts cell at Testing or above."""

    def test_both_values_are_accepted_at_every_level_from_testing_up(self):
        for level in ("production", "live", "partly-live"):
            for via in ACCOUNTS_VIA:
                with self.subTest(level=level, via=via):
                    self.assertEqual(_via_problems({"level": level, "text": "t [[CH-0001]]", "via": via}), [])

    def test_beside_a_where_tag_on_a_testing_cell(self):
        cell = {"level": "testing", "where": "testnet", "text": "t [[CH-0001]]", "via": "contracts"}
        self.assertEqual(_via_problems(cell), [])

    def test_refused_at_planned_and_below(self):
        for level in ("planned", "research", "none", "not-covered", "na"):
            with self.subTest(level=level):
                cell = {"level": level, "text": "t [[CH-0001]] (searched 2026-12-14)", "via": "contracts"}
                self.assertTrue(_via_problems(cell))

    def test_refused_with_an_unknown_value(self):
        self.assertTrue(_via_problems({"level": "live", "text": "t [[CH-0001]]", "via": "contract"}))

    def test_refused_on_another_layer(self):
        cell = {"level": "live", "text": "t [[CH-0001]]", "via": "contracts"}
        self.assertTrue(_via_problems(cell, layer="consensus"))

    def test_refused_on_another_category(self):
        cell = {"level": "live", "text": "t [[CH-0001]]", "via": "contracts"}
        self.assertTrue(_via_problems(cell, where="categories/smart-wallets.json#x"))


class UsableTodayTest(unittest.TestCase):
    """plan#D6, D41: the rule, for every level and both tags."""

    EXPECTED = {
        "production": "yes", "live": "yes", "partly-live": "yes", "testing": "not-yet", "planned": "not-yet",
        "research": "not-yet", "none": "not-yet", "not-covered": "not-yet", "na": "na",
    }

    def test_every_level_is_answered(self):
        self.assertEqual(set(self.EXPECTED), set(LEGEND))
        for level, answer in self.EXPECTED.items():
            with self.subTest(level=level):
                self.assertEqual(category_page.usable_today({"level": level}), answer)

    def test_contracts_only_is_via_a_smart_account_on_mainnet_levels(self):
        for level in ("production", "live", "partly-live"):
            with self.subTest(level=level):
                self.assertEqual(category_page.usable_today({"level": level, "via": "contracts"}), "smart-account")
        self.assertEqual(category_page.usable_today({"level": "testing", "via": "contracts"}), "not-yet")

    def test_backup_key_only_is_not_yet(self):
        for level in ("production", "live", "partly-live", "testing"):
            with self.subTest(level=level):
                self.assertEqual(category_page.usable_today({"level": level, "via": "backup"}), "not-yet")

    def test_each_answer_has_its_words(self):
        self.assertEqual(category_page.USABLE_TODAY_LABELS,
                         {"yes": "Yes", "smart-account": "Via a smart account", "not-yet": "Not yet", "na": "n/a"})


class BadgeTest(unittest.TestCase):
    """plan#D25, D39: the badge reads level, then `where`, then `via`."""

    @classmethod
    def setUpClass(cls):
        cls.site, _ = category_pages(FIXTURE_RANK_FILE)

    def cell_html(self, cell: dict) -> str:
        return category_page._layer_cell(cell, self.site, PageContext("chains.html"), more_href="#e-x-accounts",
                                         label="Accounts", row_name="X")

    def test_testing_testnet_contracts_only(self):
        shown = self.cell_html({"level": "testing", "where": "testnet", "via": "contracts", "text": "t"})
        self.assertRegex(shown, r'Testing</span> <span class="where">\(testnet\)</span> '
                                r'<span class="via">\u00b7 contracts only</span><br>')

    def test_partly_live_backup_key_only(self):
        shown = self.cell_html({"level": "partly-live", "via": "backup", "text": "t"})
        self.assertRegex(shown, r'Partly live</span> <span class="via">\u00b7 backup key only</span><br>')

    def test_no_tag_no_via_span(self):
        self.assertNotIn('class="via"', self.cell_html({"level": "live", "text": "t"}))


class RenderedChainsTest(unittest.TestCase):
    """plan#D13, D29, D30, D31 on the built Blockchains page and a page of another category."""

    @classmethod
    def setUpClass(cls):
        cls.site, pages = category_pages(FIXTURE_RANK_FILE)
        cls.chains = pages["chains.html"]
        cls.other = pages["smart-wallets.html"]
        cls.rows = {row["id"]: row for row in cls.site.categories["chains"]["entries"]}

    def test_every_chain_row_says_usable_today_from_its_accounts_cell(self):
        found = {match["id"]: match["row"] for match in ROW.finditer(self.chains)}
        self.assertEqual(set(found), set(self.rows))
        for row_id, row in found.items():
            accounts = (self.rows[row_id].get("layers") or {}).get("accounts")
            if not accounts:
                continue
            words = category_page.USABLE_TODAY_LABELS[category_page.usable_today(accounts)]
            with self.subTest(row=row_id):
                heading = row[row.index("<th scope=\"row\""):row.index("</th>")]
                self.assertIn(f'<span class="usable-today">Usable today: <strong>{words}</strong></span>', heading)
                filter_text = re.search(r'data-filter-text="([^"]*)"', heading).group(1)
                self.assertIn(category_page.fold_for_filter(f"Usable today {words}"), filter_text)

    def test_every_row_shows_when_it_was_checked(self):
        for page, category_id in ((self.chains, "chains"), (self.other, "smart-wallets")):
            for row in self.site.categories[category_id]["entries"]:
                with self.subTest(category=category_id, row=row["id"]):
                    start = page.index(f'<tr id="row-{row["id"]}"')
                    heading = page[start:page.index("</th>", start)]
                    self.assertIn(f'<span class="row-checked">Checked <time datetime="{row["as_of"]}">', heading)

    def test_usable_today_is_on_blockchains_only(self):
        self.assertNotIn('class="usable-today"', self.other)

    def test_no_filter_button_for_usable_today(self):
        bar = self.chains[self.chains.index('<div class="table-filter"'):self.chains.index('<div class="row-filter"')]
        self.assertNotIn("Usable today", bar)

    def test_sort_by_sits_above_the_table_hidden_without_the_script(self):
        for page, category_id, choices in ((self.chains, "chains", ["rank", "name", "checked"]),
                                           (self.other, "smart-wallets", ["name", "checked"])):
            with self.subTest(category=category_id):
                box = re.search(rf'<div class="sort-by" data-sort-table="table-{category_id}" hidden>.*?</div>', page)
                self.assertIsNotNone(box)
                self.assertLess(box.start(), page.index('<table class="status-table"'))
                self.assertEqual(re.findall(r'<option value="(\w+)">', box.group(0)), choices)
                self.assertIn(f'<label for="sort-by-{category_id}">Sort by</label>', box.group(0))

    def test_rows_keep_the_rank_order_in_the_markup(self):
        ranked = self.site.market_rank.by_entry
        order = [match["id"] for match in ROW.finditer(self.chains) if match["id"] in ranked]
        self.assertEqual(order, sorted(order, key=lambda row_id: ranked[row_id]))

    def test_the_top_ten_is_after_the_table_in_a_closed_fold(self):
        fold = self.chains.index('<details class="top-chains-fold"><summary>')
        self.assertGreater(fold, self.chains.index("</table>"))
        self.assertLess(fold, self.chains.index('id="reading-this-table"'))

    def test_the_top_10_button_is_unchanged(self):
        self.assertIn('data-filter="top10"', self.chains)

    def test_no_rank_file_no_fold_and_no_rank_choice(self):
        _, pages = category_pages(NO_RANK_FILE)
        self.assertNotIn("top-chains-fold", pages["chains.html"])
        self.assertNotIn('<option value="rank">', pages["chains.html"])
        self.assertIn('class="usable-today"', pages["chains.html"])


class SortByScriptTest(unittest.TestCase):
    """plan#D31: the control is wired in the same script as the filters."""

    def test_site_js_wires_the_control(self):
        script = (Path(__file__).resolve().parent.parent / "static" / "site.js").read_text(encoding="utf-8")
        self.assertIn("function setUpSortBy()", script)
        self.assertIn("setUpSortBy();", script)
        self.assertIn('div.sort-by[data-sort-table]', script)


class OldKeysLabelTest(unittest.TestCase):
    """plan#D27: an eleventh unranked label."""

    def test_no_migration_yet_is_a_label(self):
        self.assertEqual(len(LEGACY_KEYS_LABELS), 11)
        self.assertEqual(LEGACY_KEYS_LABELS[-1], "No migration yet")

    def test_it_passes_the_check(self):
        entry = {"id": "x", "name": "X", "as_of": "2026-12-28", "layers": {},
                 "legacy_keys": {"label": "No migration yet", "text": "No plan published.", "refs": ["CH-0001"]}}
        found = sitedata._check_legacy_keys(entry, CHAINS_WHERE, _site())
        self.assertEqual(found, [])


class AboutLegendTest(unittest.TestCase):
    """plan#D25, D26, D27: the About page states the tag's rule, the backup tag and the new label."""

    @classmethod
    def setUpClass(cls):
        from pqsite.render import static_pages
        site, _ = category_pages(FIXTURE_RANK_FILE)
        cls.about = static_pages.render(site)["about.html"]

    def test_the_contracts_only_sentence_is_d26s(self):
        flat = re.sub(r"\s+", " ", self.about)
        self.assertIn("a cell gets &ldquo;contracts only&rdquo; when the chain&rsquo;s default account type still signs "
                      "classically and post-quantum verification is reachable only through a contract the holder must "
                      "deploy or move to, on a chain whose ordinary accounts are not themselves contracts.", flat)

    def test_backup_key_only_and_no_migration_yet(self):
        self.assertIn("<strong>Backup key only</strong>", self.about)
        self.assertIn("&ldquo;No migration yet&rdquo;", self.about)


class ShortRequiredTest(unittest.TestCase):
    """plan#D14 (log D455): every Blockchains Accounts and Consensus cell carries a short line, whatever its length."""

    def problems(self, cell: dict, layer: str, where: str = CHAINS_WHERE) -> list[str]:
        found = sitedata._check_entry(_entry(cell, layer), ["accounts", "consensus"], where, _site())
        return [problem.message for problem in found if problem.severity == "error" and "short line" in problem.message]

    def test_a_short_cell_without_a_short_line_is_refused(self):
        for layer in ("accounts", "consensus"):
            with self.subTest(layer=layer):
                self.assertTrue(self.problems({"level": "live", "text": "Live [[CH-0001]]"}, layer))

    def test_with_a_short_line_it_passes(self):
        cell = {"level": "live", "text": "Live [[CH-0001]]", "short": "Live"}
        self.assertEqual(self.problems(cell, "accounts"), [])

    def test_other_layers_and_categories_keep_the_threshold(self):
        self.assertEqual(self.problems({"level": "live", "text": "Live [[CH-0001]]"}, "transport"), [])
        self.assertEqual(self.problems({"level": "live", "text": "Live [[CH-0001]]"}, "accounts",
                                       where="categories/smart-wallets.json#x"), [])

    def test_every_chain_accounts_and_consensus_cell_has_one(self):
        site, _ = category_pages(FIXTURE_RANK_FILE)
        missing = [(row["id"], layer) for row in site.categories["chains"]["entries"]
                   for layer in ("accounts", "consensus")
                   if layer in (row.get("layers") or {}) and not row["layers"][layer].get("short")]
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
