"""The Bitcoin exposed-keys page, `bitcoin-exposure.html` (D258).

What the page has to let a reader do: see which of the 100 largest Bitcoin addresses already have their public key
on the chain, know the rule that makes each one exposed, check any row against the chain themselves, and read the
other published counts beside ours without being told which is "the" number.

Three kinds of test here, and the second is the one that matters:

- **the page against its data**: every rule, row, proof, comparison and caveat in the file reaches the page, and
  the figures it prints are the figures the rows give.
- **the rule that no row names an owner**, run against made-up rows. Publishing a balance beside a name this
  project cannot verify is the one mistake on this page that would do real harm, so the loader is shown to
  *reject* such a row, not merely to accept today's data, which has no name in it to reject.
- **the wiring**: the page is in the Networks column, the sitemap, and its `<lastmod>` is the day the chain was
  read and not the build day.

Deliberately not repeated here: the header menu's keyboard behaviour (`test_header_nav_73.py` owns it), paragraph
length (`test_paragraph_length.py` runs over every page including this one), and the reference contract
(`test_coverage_data.py` globs `data/references/*.json`, so `bitcoin-exposure.json` is already in it).
"""

from __future__ import annotations

import html
import json
import re
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from pqsite import sitedata
from pqsite.render import PAGES
from pqsite.render.base import PAGES_WITH_CONTENTS, category_columns, human_date
from pqsite.render.bitcoin_exposure import PAGE_PATH, TITLE, WHY_WORDS, as_of
from pqsite.render.sitemap import page_url, sitemap_xml
from pqsite.sitedata import (
    BITCOIN_EXPOSURE_NAMES_AN_OWNER, BITCOIN_EXPOSURE_ROWS, BITCOIN_EXPOSURE_WHY, MENU_PAGES_IN_SECTIONS,
)

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "bitcoin-exposure.json"
TAG = re.compile(r"<[^>]+>")


def load_site() -> sitedata.Site:
    return sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")


def render_all(site: sitedata.Site) -> dict[str, str]:
    pages: dict[str, str] = {}
    for render_group in PAGES.values():
        pages.update(render_group(site))
    return pages


def words_of(page_html: str) -> str:
    """The page as the words a reader sees, so a test asks about content and not about markup."""
    return " ".join(html.unescape(TAG.sub(" ", page_html)).split())


def our_errors(site: sitedata.Site) -> list[str]:
    """The validation errors this page's data is responsible for.

    Everything else is filtered out on purpose: these tests load the site with no market-cap rank file, as the
    other test modules do, which puts one error on every chain row that carries a `cmc_id`."""
    return [problem.message for problem in site.validate()
            if problem.severity == "error" and problem.where.startswith("bitcoin-exposure.json")]


class DataContractTest(unittest.TestCase):
    """The file itself, against the contract `sitedata` states. These rules are written out here rather than
    called from the loader: a test that asks the build whether the build is happy proves nothing."""

    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(DATA_FILE.read_text(encoding="utf-8"))

    def test_the_site_loads_it_without_an_error(self):
        self.assertEqual(our_errors(load_site()), [])

    def test_every_group_the_page_draws_is_present_with_its_fields(self):
        missing = []
        for group, fields in BITCOIN_EXPOSURE_ROWS.items():
            rows = self.data.get(group)
            self.assertIsInstance(rows, list, f"{group} is not a list")
            self.assertTrue(rows, f"{group} is empty")
            for index, row in enumerate(rows):
                missing += [f"{group}[{index}].{name}" for name in fields
                            if row.get(name) in (None, "") and row.get(name) != 0]
        self.assertEqual(missing, [])

    def test_the_headline_figures_are_the_figures_the_rows_give(self):
        rows, totals = self.data["addresses"], self.data["top100"]
        self.assertEqual(totals["exposed_addresses"], len(rows))
        self.assertEqual(totals["exposed_still_holding"], sum(1 for row in rows if row["balance_btc"] > 0))
        self.assertAlmostEqual(totals["exposed_btc"], sum(row["balance_btc"] for row in rows), places=1)
        self.assertAlmostEqual(totals["checked_btc"], totals["exposed_btc"] + totals["not_exposed_btc"], places=1)
        self.assertEqual(totals["checked"], totals["exposed_addresses"] + totals["not_exposed_addresses"])

    def test_the_not_exposed_side_of_the_hundred_is_the_rows_it_stores(self):
        """Before those rows were stored, `not_exposed_btc` was the one figure on the page that nothing could
        check against anything (D300). Now it is a sum, like the exposed side."""
        rows, totals = self.data["not_exposed"], self.data["top100"]
        self.assertEqual(totals["not_exposed_addresses"], len(rows))
        self.assertAlmostEqual(totals["not_exposed_btc"], sum(row["balance_btc"] for row in rows), places=1)
        self.assertEqual(len(self.data["addresses"]) + len(rows), totals["checked"])

    def test_a_not_exposed_row_claims_no_key_has_been_published(self):
        for row in self.data["not_exposed"]:
            self.assertEqual(row["spent_outputs"], 0, row["address"])
            self.assertFalse(row["address"].startswith("bc1p"), row["address"])
            self.assertEqual(row["why"], "never spent", row["address"])

    def test_the_three_address_groups_never_hold_the_same_address_twice(self):
        groups = ("addresses", "not_exposed", "exposed_outside_top100")
        seen = [row["address"] for group in groups for row in self.data[group]]
        self.assertEqual(len(seen), len(set(seen)), "an address in two groups at once")

    def test_every_address_that_left_the_hundred_is_still_exposed(self):
        for row in self.data["exposed_outside_top100"]:
            self.assertIn(row["why"], BITCOIN_EXPOSURE_WHY, row["address"])
            if row["why"] != "taproot":
                self.assertGreater(row["spent_outputs"], 0, row["address"])

    def test_the_by_type_split_is_the_same_rows_counted_again(self):
        counted: dict[str, list] = {}
        for row in self.data["addresses"]:
            tally = counted.setdefault(row["type"], [0, 0.0])
            tally[0] += 1
            tally[1] += row["balance_btc"]
        shown = {row["type"]: [row["addresses"], row["btc"]] for row in self.data["by_type"]}
        self.assertEqual(sorted(shown), sorted(counted))
        for name, (addresses, amount) in counted.items():
            self.assertEqual(shown[name][0], addresses, name)
            self.assertAlmostEqual(shown[name][1], amount, places=1, msg=name)

    def test_the_rules_cover_every_type_the_rows_use_and_say_when_each_is_exposed(self):
        rules = {rule["type"]: rule for rule in self.data["rules"]}
        for row in self.data["addresses"]:
            self.assertIn(row["type"], rules, "an address row of a type the rules do not explain")
        # The two that are exposed with no spend at all, and so are the page's whole point about Taproot.
        self.assertEqual(rules["P2PK"]["exposed"], "always")
        self.assertEqual(rules["P2TR"]["exposed"], "always")
        for name in ("P2PKH", "P2WPKH", "P2SH", "P2WSH"):
            self.assertEqual(rules[name]["exposed"], "after one spend", name)

    def test_every_row_says_why_it_is_exposed_in_a_word_the_renderer_can_print(self):
        for row in self.data["addresses"]:
            self.assertIn(row["why"], BITCOIN_EXPOSURE_WHY, row["address"])
            self.assertIn(row["why"], WHY_WORDS, row["address"])
        # Only a Taproot row may claim Taproot as its reason; every other row has to have spent.
        for row in self.data["addresses"]:
            if row["why"] == "taproot":
                self.assertEqual(row["type"], "P2TR", row["address"])
            else:
                self.assertGreater(row["spent_outputs"], 0, row["address"])

    def test_no_row_that_carries_an_address_names_an_owner(self):
        named = [f"{group}[{index}].{name}"
                 for group in ("addresses", "proofs")
                 for index, row in enumerate(self.data[group])
                 for name in row if name.lower() in BITCOIN_EXPOSURE_NAMES_AN_OWNER]
        self.assertEqual(named, [], "address is not owner (D258): publish the address, never a name")

    def test_the_candidate_list_is_cited_as_a_starting_point_and_nothing_else(self):
        """The rich list it came from is an aggregator: it chooses which addresses to check, and every figure was
        re-read from the chain. The page has to say so, because otherwise it is a tracker copying a tracker."""
        method = " ".join(item["text"] for item in self.data["method"])
        self.assertIn("rich list", method)
        self.assertIn("read again from the chain", method)


class OwnerNameIsRefusedTest(unittest.TestCase):
    """The loader shown to reject a row that names an owner, and a total that does not match its rows.

    Both are run against made-up data. The live file has nothing wrong with it, so without these the two checks
    that matter most on this page would never execute."""

    def setUp(self):
        self.site = load_site()
        self.data = json.loads(json.dumps(self.site.bitcoin_exposure))  # a copy to spoil

    def errors(self) -> list[str]:
        self.site.bitcoin_exposure = self.data
        return our_errors(self.site)

    def test_an_address_row_with_an_owner_is_an_error(self):
        for field in BITCOIN_EXPOSURE_NAMES_AN_OWNER:
            with self.subTest(field=field):
                self.data = json.loads(json.dumps(self.site.bitcoin_exposure))
                self.data["addresses"][0][field] = "Some Exchange"
                self.assertTrue(any("names no owner" in message for message in self.errors()),
                                f"a row carrying {field!r} was accepted")

    def test_a_proof_row_with_an_owner_is_an_error(self):
        self.data["proofs"][0]["owner"] = "Some Exchange"
        self.assertTrue(any("names no owner" in message for message in self.errors()))

    def test_a_total_that_its_rows_do_not_support_is_an_error(self):
        self.data["top100"]["exposed_btc"] = 2_000_000.0
        self.assertTrue(any("exposed_btc says" in message for message in self.errors()))

    def test_a_dropped_row_is_an_error_because_the_count_no_longer_matches(self):
        self.data["addresses"] = self.data["addresses"][:-1]
        self.assertTrue(any("exposed_addresses says" in message for message in self.errors()))

    def test_an_unknown_reason_is_an_error(self):
        self.data["addresses"][0]["why"] = "quantum"
        self.assertTrue(any("is not one of" in message for message in self.errors()))

    def test_a_build_day_as_of_is_refused_because_the_date_must_come_from_the_data(self):
        self.data["as_of"] = "yesterday"
        self.assertTrue(any("is not a YYYY-MM-DD date" in message for message in self.errors()))

    def test_a_not_exposed_total_that_its_rows_do_not_support_is_an_error(self):
        self.data["top100"]["not_exposed_btc"] = 9_000_000.0
        self.assertTrue(any("not_exposed_btc says" in message for message in self.errors()))

    def test_a_dropped_not_exposed_row_is_an_error_because_the_count_no_longer_matches(self):
        self.data["not_exposed"] = self.data["not_exposed"][:-1]
        self.assertTrue(any("not_exposed_addresses says" in message for message in self.errors()))

    def test_a_not_exposed_row_that_has_spent_is_an_error(self):
        """The group's whole claim is that these addresses have published no key, so a spend contradicts it."""
        self.data["not_exposed"][0]["spent_outputs"] = 3
        self.assertTrue(any("belongs in `addresses`" in message for message in self.errors()))

    def test_a_taproot_address_cannot_be_listed_as_not_exposed(self):
        self.data["not_exposed"][0]["address"] = "bc1pdwu79dady576y3fupmm82m3g7p2p9f6hgyeqy0tdg7ztxg7xrayqlkl8j9"
        self.assertTrue(any("cannot be listed as not exposed" in message for message in self.errors()))

    def test_a_row_that_left_the_hundred_still_has_to_say_why_it_is_exposed(self):
        self.data["exposed_outside_top100"][0]["why"] = "never spent"
        self.assertTrue(any("is not one of" in message for message in self.errors()))

    def test_a_not_exposed_row_with_an_owner_is_an_error(self):
        self.data["not_exposed"][0]["owner"] = "Some Exchange"
        self.assertTrue(any("names no owner" in message for message in self.errors()))

    def test_a_by_type_line_that_no_row_supports_is_an_error(self):
        self.data["by_type"] = self.data["by_type"] + [{"type": "P2TR-2", "addresses": 1, "btc": 1.0}]
        self.assertTrue(any("is in no address row" in message for message in self.errors()))


class ThePageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = load_site()
        cls.pages = render_all(cls.site)
        cls.page = cls.pages[PAGE_PATH]
        cls.words = words_of(cls.page)
        cls.data = cls.site.bitcoin_exposure

    def test_the_page_is_built_at_its_own_path(self):
        self.assertIn(PAGE_PATH, self.pages)
        self.assertIn(TITLE, self.words)

    def test_every_exposed_address_reaches_the_page(self):
        for row in self.data["addresses"]:
            self.assertIn(row["address"], self.page, row["address"])

    def test_the_page_prints_no_address_the_data_does_not_hold(self):
        """A reader who finds an address here must be able to find it in the data. The page builds every row from
        the file, so an address in the HTML and not in the file would mean one was written into the prose."""
        known = {row["address"] for row in self.data["addresses"]}
        known |= {row["address"] for row in self.data["exposed_outside_top100"]}
        known |= {proof["address"] for proof in self.data["proofs"]}
        found = set(re.findall(r"\b(?:bc1[a-z0-9]{39,59}|[13][a-km-zA-HJ-NP-Z1-9]{25,34})\b", self.words))
        self.assertEqual(found - known, set())

    def test_the_rules_are_on_the_page_before_the_results(self):
        self.assertLess(self.words.index("When a Bitcoin public key becomes visible"),
                        self.words.index("The 100 largest addresses, read from the chain"))
        for rule in self.data["rules"]:
            self.assertIn(rule["when"], self.words, rule["type"])

    def test_the_page_says_an_address_is_not_an_owner(self):
        self.assertIn("An address is not an owner", self.words)
        self.assertIn("names nobody", self.words)

    def test_each_balance_and_spend_count_is_printed_as_the_data_holds_it(self):
        for row in self.data["addresses"]:
            self.assertIn(f"{row['balance_btc']:,.2f}", self.page, row["address"])
            self.assertIn(f"{row['spent_outputs']:,}", self.page, row["address"])

    def test_the_addresses_that_hold_nothing_are_listed_with_the_reason(self):
        """Every address that holds nothing has now left the hundred largest (D300), and the sentence that
        explains why an empty row stays listed moved into that section with them."""
        empty = [row for row in self.data["exposed_outside_top100"] if row["balance_btc"] == 0]
        self.assertTrue(empty, "no empty row left: drop this test with the sentence it guards")
        self.assertIn(f"{len(empty)} of them hold nothing at all", self.words)

    def test_the_addresses_that_left_the_hundred_are_shown_and_counted_towards_nothing(self):
        """Dropping them would make the headline fall for a reason that is not exposure, so they are kept out of
        the figures but still printed, and the page says which of the two it is doing."""
        left = self.data["exposed_outside_top100"]
        self.assertTrue(left)
        for row in left:
            self.assertIn(row["address"], self.page, row["address"])
        self.assertIn("Exposed, and no longer among the hundred largest", self.words)
        self.assertIn("count towards none of the figures above", self.words)
        # None of them is in the hundred, so none is in the exposed total.
        counted = {row["address"] for row in self.data["addresses"]}
        self.assertEqual(counted & {row["address"] for row in left}, set())

    def test_the_early_p2pk_note_sits_with_the_type_breakdown(self):
        """The by-type table has no P2PK row and cannot have one, because such an output carries no address. The
        page says so where the five types are in front of the reader, not in the method."""
        self.assertIn("The largest exposed holdings of all are not on this list", self.words)
        self.assertIn("the key has been readable all along", self.words)
        # Anchored on visible text: the by-type table's caption is an aria-label, which a reader never sees and
        # `words_of` strips, so the paragraph that introduces the table stands in for it.
        # Anchored on prose that appears once: the by-type table's caption is an aria-label, which a reader never
        # sees and `words_of` strips, and a section heading also appears in the "On this page" list at the top.
        note = self.words.index("The largest exposed holdings of all")
        self.assertGreater(note, self.words.index("Script addresses carry the most of it"))
        self.assertLess(note, self.words.index("The Spends column is how many outputs"))
        self.assertIn('id="figures"', self.page[:self.page.index("The largest exposed holdings of all")])

    def test_the_page_never_names_the_holder_of_the_early_coins(self):
        """The maintainer asked whether those rows could be marked with a possible owner and the answer was no:
        the attribution rests on a mining pattern, not on proof, and this site names no private individual
        (D258). The note describes the coins by what makes them reachable instead, so nothing here needs a name."""
        for name in ("Nakamoto", "Patoshi"):
            self.assertNotIn(name, self.page, f"the page names {name}")

    def test_the_never_spent_addresses_are_stored_but_not_printed(self):
        """The reason they are stored is that the build can then hold `not_exposed_btc` to real rows. Printing a
        table of addresses that have published no key is a different decision, and this page has not taken it."""
        self.assertEqual(len(self.data["not_exposed"]), self.data["top100"]["not_exposed_addresses"])
        for row in self.data["not_exposed"]:
            self.assertNotIn(row["address"], self.page, row["address"])

    def test_the_comparison_keeps_every_source_and_what_its_method_measures(self):
        self.assertGreaterEqual(len(self.data["comparison"]), 3)
        for row in self.data["comparison"]:
            self.assertIn(row["source"], self.words, row["source"])
            self.assertIn(row["figure"], self.words, row["source"])
            self.assertIn(row["difference"], self.words, row["source"])

    def test_the_comparison_names_no_single_number_as_the_answer(self):
        """The three figures differ because they measure different things; the page has to say that rather than
        pick one (the brief for this page, and D258)."""
        self.assertIn("None of the three contradicts another", self.words)
        self.assertIn("three different measurements", self.words)

    def test_a_falling_share_is_not_read_as_a_falling_risk(self):
        self.assertIn("no key becomes private again", self.words)

    def test_every_caveat_reaches_the_page(self):
        for caveat in self.data["caveats"]:
            self.assertIn(words_of(caveat["text"]).replace("[[", "").split(" [[")[0][:60], self.words)

    def test_the_p2pk_estimate_is_given_as_a_range_in_millions(self):
        self.assertIn("1.6 million and 1.9 million", self.words)
        self.assertIn("order of magnitude", self.words)
        self.assertIn("only 80 blocks were read", self.words)

    def test_the_page_cites_the_sources_its_data_names(self):
        for group in ("method", "caveats", "comparison"):
            for item in self.data[group]:
                for ref_id in re.findall(r"\[\[([A-Z]{2}-\d+)\]\]", json.dumps(item)) + item.get("refs", []):
                    self.assertIn(f'id="ref-{ref_id}"', self.page, ref_id)

    def test_no_unresolved_marker_is_printed(self):
        self.assertNotIn("[[", self.page)

    def test_the_addresses_are_largest_first(self):
        balances = [row["balance_btc"] for row in self.data["addresses"]]
        self.assertEqual(balances, sorted(balances, reverse=True))

    def test_the_table_can_be_filtered_and_reads_as_cards_on_a_phone(self):
        self.assertIn('data-filter-list data-filter-noun="addresses"', self.page)
        self.assertEqual(self.page.count("data-filter-item"), len(self.data["addresses"]))
        self.assertIn('data-label="Balance (BTC)"', self.page)


class DollarColumnTest(unittest.TestCase):
    """The dollar column, and the two paths it has (D258, and #D5's storage rule reused).

    The price lives outside the repository, so **the path that matters most is the missing one**: an ordinary
    build finds no price file and must still produce the page, with no column, no empty cells and no zeros.
    """

    PRICE = {"source": "CoinMarketCap", "price_usd": 100_000.0, "fetched_at": "2026-12-22T16:45Z"}

    def page_with(self, price: dict | None) -> tuple[str, sitedata.Site]:
        with tempfile.TemporaryDirectory() as folder:
            price_file = Path(folder) / "bitcoin-price.json"
            if price is not None:
                price_file.write_text(json.dumps(price), encoding="utf-8")
            site = sitedata.load(ROOT / "data", ROOT / "content",
                                 rank_file=ROOT / "no-rank-file.json", price_file=price_file)
            return PAGES["bitcoin-exposure"](site)[PAGE_PATH], site

    def test_without_a_price_file_the_page_builds_with_no_dollar_column(self):
        page_html, site = self.page_with(None)
        self.assertIsNone(site.bitcoin_price)
        self.assertEqual(our_errors(site), [], "a missing price file is not an error")
        self.assertNotIn("Value (USD)", page_html)
        self.assertNotIn("Data provided by CoinMarketCap.com", page_html)
        self.assertNotIn("Every dollar figure here", page_html)
        # The page is still the page: the balances and the rest of the table are untouched.
        self.assertIn('data-label="Balance (BTC)"', page_html)
        self.assertIn("The exposed addresses", words_of(page_html))

    def test_with_a_price_file_every_drawn_address_row_carries_its_value(self):
        page_html, site = self.page_with(self.PRICE)
        self.assertIsNotNone(site.bitcoin_price)
        drawn = len(site.bitcoin_exposure["addresses"]) + len(site.bitcoin_exposure["exposed_outside_top100"])
        self.assertEqual(page_html.count('data-label="Value (USD)"'), drawn)
        # The not-exposed rows are not drawn, so they get no cell of their own.
        self.assertEqual(drawn, len(site.bitcoin_exposure["addresses"]) + 6)

    def test_the_dollar_figures_are_the_balance_times_the_one_price(self):
        page_html, site = self.page_with(self.PRICE)
        row = site.bitcoin_exposure["addresses"][0]
        self.assertIn(f"${row['balance_btc'] * 100_000:,.0f}", page_html)
        totals = site.bitcoin_exposure["top100"]
        for figure in ("exposed_btc", "not_exposed_btc"):
            self.assertIn(f"${totals[figure] * 100_000:,.0f}", page_html, figure)

    def test_no_dollar_figure_is_printed_to_the_cent(self):
        """A balance to eight decimals times a price quoted to the dollar makes no meaningful cent."""
        page_html, _ = self.page_with(self.PRICE)
        self.assertEqual(re.findall(r"\$[\d,]+\.\d", page_html), [])

    def test_the_attribution_the_terms_require_is_on_the_page_and_linked(self):
        """CoinMarketCap's commercial terms: the product "shall prominently provide attribution ... as follows:
        'Data provided by CoinMarketCap.com' and shall include a hyperlink to such website" (read 2026-12-22)."""
        page_html, _ = self.page_with(self.PRICE)
        self.assertIn("Data provided by CoinMarketCap.com", page_html)
        self.assertIn('href="https://coinmarketcap.com/"', page_html)
        self.assertIn('class="attribution"', page_html)

    def test_the_page_says_which_of_its_numbers_stays_true(self):
        """The balances are pinned to a block; the price is pinned to nothing. A reader cannot tell them apart
        unless the page says so, which is why the dollar column needed asking about at all."""
        words = words_of(self.page_with(self.PRICE)[0])
        self.assertIn("balance multiplied by one bitcoin price", words)
        self.assertIn("will be out of date within the hour", words)
        self.assertIn("22 December 2026 at 16:45 UTC", words)
        # supply_btc is older than the balances, and the page dates it rather than letting a reader assume.
        self.assertIn("not refreshed with the balances", words)

    def test_the_price_instant_keeps_the_one_date_format(self):
        """#D28, #D44: every `<time datetime>` the build writes is a plain date, and its words are `human_date`
        of it. A price needs a minute, so the minute sits beside the `<time>` as words instead of inside it."""
        page_html, _ = self.page_with(self.PRICE)
        for iso, shown in re.findall(r'<time datetime="([^"]*)">([^<]*)</time>', page_html):
            self.assertRegex(iso, r"^\d{4}(-\d{2}(-\d{2})?)?$", f"{iso!r} is a timestamp, not a date")
            self.assertEqual(shown, human_date(iso))
        self.assertIn('<time datetime="2026-12-22">22 December 2026</time> at 16:45 UTC', page_html)

    def test_the_supply_is_dated_from_the_data_and_not_from_this_year(self):
        """The supply figure is older than the balances. Dating it in the renderer would go stale in silence the
        next time it is refreshed, so the date is a field and the page reads it."""
        _, site = self.page_with(self.PRICE)
        self.assertEqual(site.bitcoin_exposure["supply_as_of"], "2026-12-18")
        self.assertLess(site.bitcoin_exposure["supply_as_of"], site.bitcoin_exposure["as_of"])

    def site_priced(self, fetched_at: str) -> sitedata.Site:
        """A site carrying one price, built without touching the live cache file, so these tests do not depend on
        when they run or on whether anyone has refreshed the price today."""
        site = sitedata.Site(categories={}, refs={}, terms={}, algorithms={}, timeline=[], guidance=[],
                             gaps=[], lessons=[], snapshot="")
        site.bitcoin_price = sitedata.BitcoinPrice("CoinMarketCap", 45_517.93, fetched_at, "/fixture/price.json")
        return site

    def test_a_price_within_the_week_says_nothing_and_one_past_it_warns(self):
        """Both sides of the boundary: a 6-day-old price warning would be as wrong as a 30-day-old one staying
        silent, and only the pair of them pins the limit where the maintainer put it."""
        read_on = date(2026, 12, 1)
        self.assertEqual(sitedata.PRICE_STALE_DAYS, 7)
        for age in (0, 1, 6, 7):
            with self.subTest(age=age):
                problems = sitedata._check_bitcoin_price(self.site_priced("2026-12-01T15:45Z"),
                                                         today=read_on + timedelta(days=age))
                self.assertEqual(problems, [], f"a price read {age} days ago is not stale")
        for age in (8, 23, 400):
            with self.subTest(age=age):
                problems = sitedata._check_bitcoin_price(self.site_priced("2026-12-01T15:45Z"),
                                                         today=read_on + timedelta(days=age))
                self.assertEqual(len(problems), 1)
                self.assertEqual(problems[0].severity, "warning", "a stale price is never an error")
                # The age itself, so the reader knows what to do rather than going looking for what "stale" means.
                self.assertIn(f"read {age} days ago", problems[0].message)
                self.assertIn("2026-12-01T15:45Z", problems[0].message)
                self.assertIn("CoinMarketCap", problems[0].message, "say where the figure comes from")

    def test_a_stale_price_still_renders_its_column(self):
        """The maintainer rejected the disappearing variant: a stale figure that announces itself beats a page
        that silently loses a column. The warning is the whole of the consequence."""
        page_html, _ = self.page_with({**self.PRICE, "fetched_at": "2020-01-01T00:00Z"})
        self.assertIn("Value (USD)", page_html)
        self.assertIn("Data provided by CoinMarketCap.com", page_html)
        self.assertIn("1 January 2020 at 00:00 UTC", words_of(page_html))

    def test_a_price_with_no_readable_date_is_not_passed_over_in_silence(self):
        """Skipping it quietly is the exact failure this check exists to prevent."""
        problems = sitedata._check_bitcoin_price(self.site_priced("who knows"), today=date(2026, 12, 22))
        self.assertEqual(len(problems), 1)
        self.assertEqual(problems[0].severity, "warning")
        self.assertIn("cannot tell how old this figure is", problems[0].message)

    def test_no_price_file_means_nothing_to_warn_about(self):
        site = self.site_priced("2020-01-01T00:00Z")
        site.bitcoin_price = None
        self.assertEqual(sitedata._check_bitcoin_price(site, today=date(2026, 12, 22)), [])

    def test_the_staleness_check_runs_in_the_build(self):
        """Wired into `validate`, so it reaches the build's own warning list rather than only these tests."""
        site = self.site_priced("2020-01-01T00:00Z")
        stale = [p for p in site.validate() if "the bitcoin price was read" in p.message]
        self.assertEqual(len(stale), 1, "validate() does not reach the price staleness check")

    def test_a_missing_price_file_now_says_so_without_failing_the_build(self):
        """The whole claim, in one test: absent file, warning present, column absent, no error, page otherwise
        intact. The silence was the defect — 108 lines of published figure can leave a committed page while the
        build reports success — but a fresh checkout has no price file and must still build."""
        unpriced, site = self.page_with(None)
        self.assertIsNone(site.bitcoin_price)
        problems = site.validate()
        # These tests load with no rank file, which errors on every chain with a `cmc_id` (#D5); the claim here is
        # that the *price* contributes no error, not that the fixture site is error-free.
        self.assertEqual([p for p in problems if p.severity == "error" and "price" in p.where], [],
                         "a missing price file never fails the build")
        spoke = [p for p in problems if "no bitcoin price file" in p.message]
        self.assertEqual(len(spoke), 1, "a missing price file is no longer silent")
        self.assertEqual(spoke[0].severity, "warning")
        self.assertIn("normal state for a fresh checkout", spoke[0].message, "say it is not a fault")
        self.assertIn("CoinMarketCap", spoke[0].message, "say what writes the file")
        # Column absent, and the rest of the page untouched: same rows, same headings, no stray dollar figures.
        priced, _ = self.page_with(self.PRICE)
        self.assertNotIn("Value (USD)", unpriced)
        # Named rather than a blanket ban on "$": the comparison section legitimately quotes a source's own
        # dollar figure, so what must be absent is everything this column computes, not every dollar sign.
        for gone in ("Every dollar figure here", "Data provided by CoinMarketCap.com", "1,540,701 BTC ("):
            self.assertNotIn(gone, unpriced, gone)
        self.assertEqual(unpriced.count("data-filter-item"), priced.count("data-filter-item"))
        for kept in ("The largest exposed holdings of all", "Script addresses carry the most of it",
                     'data-label="Balance (BTC)"', "Exposed, and no longer among the hundred largest"):
            self.assertIn(kept, unpriced, kept)

    def test_a_missing_rank_file_is_an_error_and_stays_one(self):
        """Not the same case, and the difference is load-bearing. #D5 makes a missing or unusable rank file an
        **error**, so the Rank column cannot vanish in silence the way the dollar column could. Pinned here so
        nobody softens it to a warning by analogy with the price."""
        site = sitedata.load(ROOT / "data", ROOT / "content",
                             rank_file=ROOT / "no-such-rank-file.json", price_file=ROOT / "no-such-price.json")
        errors = [p for p in site.validate() if p.severity == "error"]
        self.assertTrue(errors, "a missing rank file must still fail the build")
        self.assertTrue(any("rank file" in p.message and "missing" in p.message for p in errors), errors[:3])

    def test_the_rank_warns_at_a_month_and_the_price_at_a_week(self):
        """The windows differ because the figures do: a rank unchanged for a week is very likely still correct,
        and a 7-day window there would announce a problem that is not one."""
        self.assertEqual(sitedata.RANK_STALE_DAYS, 30)
        self.assertEqual(sitedata.PRICE_STALE_DAYS, 7)
        read_on = date(2026, 12, 15)
        for age, expected in ((0, 0), (7, 0), (29, 0), (30, 0), (31, 1), (400, 1)):
            with self.subTest(age=age):
                site = sitedata.Site(categories={}, refs={}, terms={}, algorithms={}, timeline=[], guidance=[],
                                     gaps=[], lessons=[], snapshot="")
                site.market_rank = sitedata.MarketRank("CoinMarketCap", "2026-12-15", {"solana": 5},
                                                       "/fixture/market-rank.json")
                problems = sitedata._check_market_rank_age(site, today=read_on + timedelta(days=age))
                self.assertEqual(len(problems), expected, f"rank read {age} days ago")
                if expected:
                    self.assertEqual(problems[0].severity, "warning")
                    self.assertIn(f"read {age} days ago", problems[0].message)
                    self.assertIn("chains.html", problems[0].message, "name the columns that still show it")

    def test_a_malformed_price_file_is_an_error_rather_than_a_wrong_number(self):
        for broken in ({"source": "CoinMarketCap"}, {"source": "C", "price_usd": 0, "fetched_at": "x"},
                       {"source": "C", "price_usd": 1.0, "fetched_at": ""}):
            with self.subTest(broken=broken):
                with tempfile.TemporaryDirectory() as folder:
                    price_file = Path(folder) / "bitcoin-price.json"
                    price_file.write_text(json.dumps(broken), encoding="utf-8")
                    site = sitedata.load(ROOT / "data", ROOT / "content",
                                         rank_file=ROOT / "no-rank-file.json", price_file=price_file)
                self.assertIsNone(site.bitcoin_price)
                self.assertTrue([p for p in site.validate() if p.severity == "error"], broken)


class WiringTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = load_site()
        cls.pages = render_all(cls.site)

    def test_the_networks_column_lists_it_after_node_upgrades(self):
        networks = next(column for column in category_columns(self.site) if column.column_id == "networks")
        targets = [link.target for link in networks.links]
        self.assertEqual(targets[:4], ["chains.html", "bitcoin-layers.html", "node-upgrades.html", PAGE_PATH])
        listed = next(page for page in MENU_PAGES_IN_SECTIONS if page.page_path == PAGE_PATH)
        self.assertTrue(listed.nav_line, "a page in the menu carries a line, as the categories around it do")

    def test_it_carries_a_breadcrumb_and_not_the_in_this_section_line(self):
        page_html = self.pages[PAGE_PATH]
        self.assertIn('<nav class="breadcrumb"', page_html)
        self.assertNotIn('<p class="section-siblings">', page_html)

    def test_it_has_an_on_this_page_list_because_it_is_long(self):
        self.assertIn(PAGE_PATH, PAGES_WITH_CONTENTS)
        self.assertIn('<details class="page-toc">', self.pages[PAGE_PATH])

    def test_the_sitemap_lists_it_with_the_day_the_chain_was_read(self):
        xml = sitemap_xml(self.site, sorted(self.pages))
        self.assertIn(f"<loc>{page_url(PAGE_PATH)}</loc>", xml)
        self.assertEqual(as_of(self.site), self.site.bitcoin_exposure["as_of"])
        block = xml[xml.index(page_url(PAGE_PATH)):]
        self.assertIn(f"<lastmod>{as_of(self.site)}</lastmod>", block[:block.index("</url>")])

    def test_a_site_without_the_file_still_builds_the_page(self):
        """The data file is optional, as every other optional file is: the page says so instead of failing.

        A site of its own, not this class's: emptying the shared one would leave the tests that run after this
        asking the sitemap about data that is no longer there."""
        site = load_site()
        site.bitcoin_exposure = {}
        page_html = PAGES["bitcoin-exposure"](site)[PAGE_PATH]
        self.assertIn("no data yet", words_of(page_html))
        self.assertEqual(our_errors(site), [])
        self.assertEqual(as_of(site), "")


if __name__ == "__main__":
    unittest.main()
