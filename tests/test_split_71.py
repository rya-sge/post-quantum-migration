"""The three-column split of the provider pages (plan pq-provider-split-paths, #71: D3-D7, D23, US1, US2).

Six provider pages (custody, MPC & wallet infrastructure, centralised exchanges, HSM & cloud KMS, secure enclaves,
software key management) rate keys and TLS transport apart. Transport is secondary: shown in the table and in the
summary line, never counted in a row's summary or the home counts. The build warns when a row uses a post-quantum
key exchange but its transport cell is missing or none. Every transport cell is cited, `na` with its reason, or
`none` with the D7 sentence.

The per-row layer check of tests/test_two_columns.py covers the four older pages; it is not repeated here.
"""

from __future__ import annotations

import copy
import re
import unittest
from collections import Counter
from pathlib import Path

from pqsite import sitedata
from pqsite.render import PAGES
from pqsite.render.category import KEY_TECH_LAYER, SECONDARY_LAYERS
from pqsite.render.home import entry_level
from pqsite.sitedata import LEGEND
from tests.test_two_columns import load

ROOT = Path(__file__).resolve().parents[1]
# pq-provider-split-paths#D2, #D3: the five split pages, then Software KMS (log D113), which already had three columns.
SPLIT_PAGES = ("custody", "mpc-wallets", "exchanges", "hsm-kms", "enclaves")
PROVIDER_PAGES = SPLIT_PAGES + ("software-kms",)
SPLIT_LAYERS = ["keys", "chain-support", "transport"]
SOFTWARE_KMS_LAYERS = ["keys", "certificates", "transport"]
TRANSPORT = "transport"
KEY_EXCHANGE_PURPOSE = "key exchange / transport"
LEVEL_RANK = {level: rank for rank, level in enumerate(LEGEND)}  # most advanced first, as on the home page
# pq-provider-split-paths#D7: the exact sentence of a transport cell whose search found nothing.
D7_NONE_SENTENCE = re.compile(r"No post-quantum key exchange documented on its own pages \(searched \d{4}-\d{2}-\d{2}\)$")
NOT_COUNTED_LABEL = "<strong>TLS transport (not counted in the row&#x27;s summary):</strong>"
TRANSPORT_WARNING = "key exchange use but transport cell"


def load_site() -> sitedata.Site:
    return sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")


def counted_level(entry: dict) -> str:
    """The row's summary, worked out here without `entry_level`: its most advanced layer other than transport."""
    levels = [cell["level"] for layer, cell in entry["layers"].items() if layer != TRANSPORT and cell["level"] in LEVEL_RANK]
    return min(levels, key=LEVEL_RANK.__getitem__, default="not-recorded")


def row_cells(page: str, entry_id: str) -> dict[str, str]:
    """A rendered row's `<td>` cells by their `data-label`."""
    row = re.search(rf'<tr id="row-{re.escape(entry_id)}"[^>]*>(.*?)</tr>', page, re.S)
    if row is None:
        raise AssertionError(f"no row {entry_id}")
    return dict(re.findall(r'<td data-label="([^"]+)"[^>]*>(.*?)</td>', row.group(1), re.S))


def key_exchange_row(category: dict) -> dict:
    """The first row whose `uses` hold a post-quantum key exchange, the shape the D5 check reads."""
    return next(entry for entry in category["entries"]
                if any(use.get("purpose") == KEY_EXCHANGE_PURPOSE for use in entry.get("uses", [])))


class ProviderDataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cats = {category_id: load(category_id) for category_id in PROVIDER_PAGES}

    def test_layer_order_on_the_six_provider_pages(self):
        # plan #71 D3: Keys, then Chain support (or Certificates on Software KMS), then TLS transport
        for category_id in SPLIT_PAGES:
            self.assertEqual(self.cats[category_id]["layers"], SPLIT_LAYERS, category_id)
        self.assertEqual(self.cats["software-kms"]["layers"], SOFTWARE_KMS_LAYERS)

    def test_every_provider_row_has_every_layer_and_no_other(self):
        # plan #71 D23, US2: every row of the six pages has a transport cell, and no `infrastructure` cell is left
        for category_id, category in self.cats.items():
            for entry in category["entries"]:
                with self.subTest(category=category_id, entry=entry["id"]):
                    self.assertEqual(list(entry["layers"]), category["layers"])

    def test_transport_cells_are_cited_na_with_a_reason_or_the_d7_sentence(self):
        # plan #71 US2, D7: a level cites its sources; `na` says why and cites the product's description;
        # `none` cites what it read or ends on the D7 sentence
        for category_id, category in self.cats.items():
            for entry in category["entries"]:
                cell = entry["layers"][TRANSPORT]
                with self.subTest(category=category_id, entry=entry["id"], level=cell["level"]):
                    cited = bool(cell.get("refs")) and bool(sitedata.REF_MARKER.search(cell["text"]))
                    if cell["level"] == "na":
                        self.assertTrue(cell["text"].startswith("Not applicable: "))
                        self.assertTrue(cited)
                    elif cell["level"] == "none":
                        self.assertTrue(cited or D7_NONE_SENTENCE.search(cell["text"]), cell["text"])
                    else:
                        self.assertIn(cell["level"], LEVEL_RANK)
                        self.assertTrue(cited)

    def test_only_products_without_a_connection_take_na(self):
        # plan #71 D7: a custodian, an MPC platform, an exchange or a networked HSM / KMS is never `na` for transport
        for category_id in ("custody", "mpc-wallets", "exchanges", "hsm-kms", "software-kms"):
            na_rows = [e["id"] for e in self.cats[category_id]["entries"] if e["layers"][TRANSPORT]["level"] == "na"]
            self.assertEqual(na_rows, [], category_id)



class SecondaryLayerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = load_site()
        cls.home = PAGES["home"](cls.site)["index.html"]

    def test_transport_is_the_one_secondary_layer(self):
        # plan #71 D4
        self.assertEqual(SECONDARY_LAYERS, {"transport"})

    def test_a_transport_level_never_raises_the_row_summary(self):
        # plan #71 D4: a copied row whose only advanced layer is transport counts at its other layers' level
        entry = copy.deepcopy(self.site.categories["custody"]["entries"][0])
        for layer in ("keys", "chain-support"):
            entry["layers"][layer] = {"level": "none", "text": "Nothing found (searched 2026-12-15)"}
        entry["layers"][TRANSPORT] = {"level": "production", "text": "Hybrid TLS [[CU-0005]]", "refs": ["CU-0005"]}
        self.assertEqual(entry_level(entry), "none")
        entry["layers"]["keys"]["level"] = "planned"
        self.assertEqual(entry_level(entry), "planned")
        del entry["layers"]["keys"], entry["layers"]["chain-support"]
        self.assertEqual(entry_level(entry), "not-recorded")

    def test_entry_level_skips_transport_on_every_provider_row(self):
        # plan #71 D4: on the real rows; at least one row is ahead on transport, so the rule is exercised
        ahead_on_transport = []
        for category_id in PROVIDER_PAGES:
            for entry in self.site.categories[category_id]["entries"]:
                self.assertEqual(entry_level(entry), counted_level(entry), f"{category_id} {entry['id']}")
                transport = entry["layers"][TRANSPORT]["level"]
                if transport in LEVEL_RANK and LEVEL_RANK[transport] < LEVEL_RANK.get(counted_level(entry), len(LEVEL_RANK)):
                    ahead_on_transport.append(entry["id"])
        self.assertTrue(ahead_on_transport)

    def test_home_counts_skip_transport(self):
        # plan #71 US1, D4: each provider category's home row counts every entry once, transport skipped
        for category_id in PROVIDER_PAGES:
            entries = self.site.categories[category_id]["entries"]
            row = re.search(rf'<tr><th scope="row"><a href="{category_id}.html">[^<]+</a></th>(.*?)</tr>', self.home)
            self.assertIsNotNone(row, category_id)
            cells = [int(number) for number in re.findall(r"<td[^>]*>(?:<strong>)?(\d+)", row.group(1))]
            counts = Counter(counted_level(entry) for entry in entries)
            self.assertEqual(cells, [len(entries)] + [counts[level] for level in LEGEND], category_id)

    def test_home_sentence_names_the_exception(self):
        # plan #71 D4 (home.py sentence, §5)
        self.assertIn("Each entry is counted once, at the most advanced status of its layers; a TLS transport layer is not counted.",
                      self.home)


class SplitPagesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = load_site()
        cls.pages = PAGES["category"](cls.site)
        cls.about = " ".join(PAGES["static"](cls.site)["about.html"].split())

    def test_table_headings_follow_the_layer_order(self):
        # plan #71 US1, D3
        for category_id in PROVIDER_PAGES:
            headings = re.findall(r'<th scope="col"[^>]*>([^<]*)</th>', self.pages[f"{category_id}.html"])
            middle = "Certificates (PKI)" if category_id == "software-kms" else "Chain support"
            self.assertEqual(headings[1:4], ["Keys (signing &amp; encryption)", middle, "TLS transport"], category_id)

    def test_summary_line_marks_transport_as_not_counted(self):
        # plan #71 D4: the per-layer summary line still lists transport, with the note, and only there
        for category_id in PROVIDER_PAGES:
            page = self.pages[f"{category_id}.html"]
            with self.subTest(category=category_id):
                self.assertEqual(page.count(NOT_COUNTED_LABEL), 1)
                self.assertIn("<strong>Keys (signing &amp; encryption):</strong>", page)
                self.assertNotRegex(page, r"<strong>(Keys \(signing &amp; encryption\)|Chain support|Certificates \(PKI\)) \(not counted")

    def test_key_technology_sits_in_the_keys_cell(self):
        # plan #71 D6: the key-technology label starts the Keys cell, never another column
        self.assertEqual(KEY_TECH_LAYER, "keys")
        shown = 0
        for category_id in SPLIT_PAGES:
            page = self.pages[f"{category_id}.html"]
            for entry in self.site.categories[category_id]["entries"]:
                cells = row_cells(page, entry["id"])
                with self.subTest(category=category_id, entry=entry["id"]):
                    keys_cell = cells["Keys (signing &amp; encryption)"]
                    if entry.get("key_tech"):
                        self.assertTrue(keys_cell.startswith('<span class="key-tech">Key technology: '))
                        shown += 1
                    else:
                        self.assertNotIn('class="key-tech"', keys_cell)
                    for label, cell in cells.items():
                        if label != "Keys (signing &amp; encryption)":
                            self.assertNotIn('class="key-tech"', cell, label)
        self.assertGreater(shown, 0)

    def test_about_states_the_counted_layer_rule(self):
        # plan #71 D4, D5: the summary is the most advanced counted layer; transport is shown but not counted
        self.assertIn("is its most advanced counted layer", self.about)
        provider_columns = re.search(r'<p id="provider-columns">(.*?)</p>', self.about)
        self.assertIsNotNone(provider_columns)
        for words in ("a key exchange never counts for it", "TLS transport", "not counted in the row&rsquo;s summary"):
            self.assertIn(words, provider_columns.group(1))


class TransportUseCheckTest(unittest.TestCase):
    """The build's D5 warning, on copied rows; no bad file is written into data/."""

    @classmethod
    def setUpClass(cls):
        cls.site = load_site()

    def _transport_warnings(self, entry: dict, layers: list[str]) -> list[str]:
        problems = sitedata._check_entry(entry, layers, f"categories/custody.json#{entry['id']}", self.site)
        return [p.message for p in problems if TRANSPORT_WARNING in p.message]

    def _copied_row(self) -> dict:
        return copy.deepcopy(key_exchange_row(self.site.categories["custody"]))

    def test_a_key_exchange_use_with_a_none_transport_cell_is_warned(self):
        # plan #71 D5
        entry = self._copied_row()
        entry["layers"][TRANSPORT] = {"level": "none", "text": "Nothing found (searched 2026-12-15)"}
        self.assertEqual(self._transport_warnings(entry, SPLIT_LAYERS), ["key exchange use but transport cell none"])

    def test_a_key_exchange_use_without_a_transport_cell_is_warned(self):
        # plan #71 D5
        entry = self._copied_row()
        del entry["layers"][TRANSPORT]
        self.assertEqual(self._transport_warnings(entry, SPLIT_LAYERS), ["key exchange use but transport cell missing"])

    def test_the_warning_reaches_the_build(self):
        # plan #71 D5: the check runs inside Site.validate, so `build.py --check` prints it
        site = load_site()
        entry = key_exchange_row(site.categories["custody"])
        entry["layers"][TRANSPORT] = {"level": "none", "text": "Nothing found (searched 2026-12-15)"}
        found = [p for p in site.validate() if TRANSPORT_WARNING in p.message]
        self.assertEqual([(p.severity, p.where) for p in found], [("warning", f"categories/custody.json#{entry['id']}")])

    def test_no_warning_when_the_cell_says_so_or_the_use_is_not_a_key_exchange(self):
        # plan #71 D5: a transport level other than none, a signing purpose, or a page without transport is quiet
        entry = self._copied_row()
        self.assertNotEqual(entry["layers"][TRANSPORT]["level"], "none")
        self.assertEqual(self._transport_warnings(entry, SPLIT_LAYERS), [])
        entry["layers"][TRANSPORT] = {"level": "none", "text": "Nothing found (searched 2026-12-15)"}
        self.assertEqual(self._transport_warnings(entry, ["keys", "chain-support"]), [])
        for use in entry["uses"]:
            use["purpose"] = "transaction signing"
        self.assertEqual(self._transport_warnings(entry, SPLIT_LAYERS), [])

    def test_the_data_has_no_such_warning_left(self):
        # plan #71 D5, US2: P2 cleared all 12 warnings; no transport cell is missing either
        messages = [p.message for p in self.site.validate()]
        self.assertEqual([m for m in messages if TRANSPORT_WARNING in m], [])
        self.assertEqual([m for m in messages if m == "no cell for layer 'transport'"], [])


if __name__ == "__main__":
    unittest.main()
