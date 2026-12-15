"""The two-column categories (pq-roadmap-site-v3#D41, #D47, #D50): custody providers, MPC & wallet
infrastructure, HSMs & cloud KMS and centralised exchanges. Their two layers, the key technology of each row,
no live Chain support without a reference, vendor links that resolve to rows of the right category, the
Coinbase cross-links (#D45), and the gap counts written in the text, which must follow the data (#D49)."""

import json
import re
import tempfile
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import category as category_page
from pqsite.sitedata import KEY_TECH_VALUES, VENDOR_LINK_CATEGORIES

ROOT = Path(__file__).resolve().parents[1]
TWO_COLUMN = ("custody", "mpc-wallets", "hsm-kms", "exchanges")
NUMBER_WORDS = {"1": 1, "2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7, "8": 8, "9": 9, "10": 10}


def load(category_id: str) -> dict:
    return json.loads((ROOT / "data" / "categories" / f"{category_id}.json").read_text(encoding="utf-8"))


def gap_text(category: dict, needle: str) -> str:
    return next(item["text"] for item in category["gaps"] if needle in item["text"])


class TwoColumnTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cats = {category_id: load(category_id) for category_id in TWO_COLUMN}

    def test_layers_key_tech_and_legend_note(self):
        for category_id, category in self.cats.items():
            self.assertEqual(category["layers"], ["keys", "chain-support", "transport"], category_id)
            self.assertTrue(category.get("legend_note"), category_id)
            for entry in category["entries"]:
                with self.subTest(entry=entry["id"]):
                    # Transport cells arrive page by page in P2; P4 makes this exact (pq-provider-split-paths#D23).
                    self.assertTrue({"keys", "chain-support"} <= set(entry["layers"]) <= {"keys", "chain-support", "transport"})
                    if category_id != "exchanges":  # exchanges: only where the exchange's own source states it (#D43)
                        self.assertIn(entry.get("key_tech"), KEY_TECH_VALUES)
                    elif "key_tech" in entry:
                        self.assertIn(entry["key_tech"], KEY_TECH_VALUES)

    def test_hsm_rows_have_no_chain_support(self):
        for entry in self.cats["hsm-kms"]["entries"]:
            self.assertEqual(entry["layers"]["chain-support"]["level"], "na", entry["id"])

    def test_no_live_chain_support_without_a_reference(self):
        for category in self.cats.values():
            for entry in category["entries"]:
                cell = entry["layers"]["chain-support"]
                if cell["level"] in ("production", "live", "partly-live", "testing", "planned", "research"):
                    self.assertTrue(cell.get("refs"), entry["id"])
                    self.assertRegex(cell["text"], r"\[\[[A-Z]{2}-\d+\]\]")

    def test_vendor_links_point_to_rows_of_the_right_category(self):
        rows = {category_id: {e["id"] for e in category["entries"]} for category_id, category in self.cats.items()}
        for category in self.cats.values():
            for entry in category["entries"]:
                for key, target in VENDOR_LINK_CATEGORIES.items():
                    if target not in rows:
                        continue  # enclaves: built by another seat; checked after the merge
                    for row_id in entry.get(key, []):
                        self.assertIn(row_id, rows[target], f"{entry['id']} {key}")
        bitgo = next(e for e in self.cats["custody"]["entries"] if e["id"] == "bitgo")
        self.assertEqual(bitgo["mpc_vendors"], ["silence-laboratories"])
        dfns = next(e for e in self.cats["mpc-wallets"]["entries"] if e["id"] == "dfns")
        self.assertEqual(dfns["hsm_vendors"], ["securosys"])
        self.assertIn(dfns["key_tech"], ("HSM", "both"))

    def test_coinbase_rows_link_each_other(self):
        custody = next(e for e in self.cats["custody"]["entries"] if e["id"] == "coinbase-custody")
        exchange = next(e for e in self.cats["exchanges"]["entries"] if e["id"] == "coinbase")
        self.assertIn({"category": "exchanges", "id": "coinbase"}, custody["see_also"])
        self.assertIn({"category": "custody", "id": "coinbase-custody"}, exchange["see_also"])
        # One fact, one row (#D45): CoreKMS stays in the custody row.
        self.assertNotIn("CU-006", json.dumps(exchange))

    def test_fireblocks_rows_link_each_other(self):
        custody = next(e for e in self.cats["custody"]["entries"] if e["id"] == "fireblocks-trust")
        platform = next(e for e in self.cats["mpc-wallets"]["entries"] if e["id"] == "fireblocks")
        self.assertIn({"category": "mpc-wallets", "id": "fireblocks"}, custody["see_also"])
        self.assertIn({"category": "custody", "id": "fireblocks-trust"}, platform["see_also"])
        # The person (N6): a provider's custody arm takes its platform's levels.
        for layer in ("keys", "chain-support"):
            self.assertEqual(custody["layers"][layer]["level"], platform["layers"][layer]["level"], layer)

    def test_every_moved_row_kept_its_references(self):
        ids = [e["id"] for c in ("custody", "mpc-wallets", "hsm-kms") for e in self.cats[c]["entries"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(ids), 44)  # second review (2026-12-13): 7 custody and 4 HSM / KMS rows; coverage plan: 6 vendors; Turnkey (pq-provider-split-paths#D11)

    def _mpc_rows(self, category_id):
        return [e for e in self.cats[category_id]["entries"] if e["key_tech"] in ("MPC", "both", "MPC + TEE")]

    def test_mpc_gap_counts_follow_the_data(self):
        for category_id, noun in (("custody", "custody providers"), ("mpc-wallets", "vendors")):
            mpc = self._mpc_rows(category_id)
            gap = gap_text(self.cats[category_id], "(key technology MPC, both or MPC + TEE)")
            self.assertIn(f"None of the {len(mpc)} {noun} here", gap)
            for entry in mpc:
                self.assertIn(entry["name"].split(" ")[0], gap, entry["id"])

    def test_chain_support_gap_counts_follow_the_data(self):
        for category_id in ("custody", "mpc-wallets"):
            entries = self.cats[category_id]["entries"]
            self.assertFalse([e for e in entries if e["layers"]["chain-support"]["level"] in ("production", "live")])
            gap = gap_text(self.cats[category_id], "chain support in production with customer assets")
            # D61: research entries (demonstrations, simulations) are named and counted like the partly-live and testing ones.
            for level in ("partly-live", "testing", "research"):
                rows = [e for e in entries if e["layers"]["chain-support"]["level"] == level]
                if not rows:
                    self.assertNotIn(f" {level} entr", gap)
                    continue
                word = "entry" if len(rows) == 1 else "entries"
                self.assertIn(f"the {len(rows)} {level} {word}", gap)
                for entry in rows:
                    self.assertIn(entry["name"], gap)

    def test_custody_none_gap_follows_the_data(self):
        entries = self.cats["custody"]["entries"]
        none = [e for e in entries if e["layers"]["chain-support"]["level"] == "none"]
        gap = gap_text(self.cats["custody"], "other custody providers here")
        self.assertIn(f"The {len(none)} other custody providers here", gap)
        for entry in none:
            self.assertIn(entry["name"], gap)
        mpc_none = [e["name"] for e in self.cats["mpc-wallets"]["entries"] if e["layers"]["chain-support"]["level"] == "none"]
        gap = gap_text(self.cats["mpc-wallets"], "have published no post-quantum chain support")
        for name in mpc_none:
            self.assertIn(name, gap)

    def test_exchange_gap_counts_follow_the_data(self):
        entries = self.cats["exchanges"]["entries"]
        for layer, needle in (("keys", "infrastructure gap"), ("chain-support", "chain-support gap")):
            counted = [e for e in entries if e["layers"][layer]["level"] in ("production", "live", "partly-live", "testing", "planned", "research")]
            gap = next(item for item in self.cats["exchanges"]["gaps"] if item.get("check") == needle)
            match = re.search(r"\b(\d+) of the (\d+) exchanges", gap["text"])
            self.assertIsNotNone(match, needle)
            self.assertEqual((int(match.group(1)), int(match.group(2))), (len(counted), len(entries)), needle)

    def test_no_market_figure_in_exchanges(self):
        text = json.dumps(self.cats["exchanges"]).casefold()
        for word in ("defillama", "coinmarketcap", "rank", "volume", "reserves of", "assets on"):
            self.assertNotIn(word, json.dumps(self.cats["exchanges"]["entries"]).casefold(), word)
        self.assertIn("selection", self.cats["exchanges"])  # provenance, never rendered
        self.assertNotIn("defillama", text.replace(json.dumps(self.cats["exchanges"]["selection"]).casefold(), ""))


class TwoColumnRenderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # A fixture rank file for every chain with a cmc_id: a cmc_id without one is a build error (#D5).
        cls.tmp = tempfile.TemporaryDirectory()
        ranks = {str(entry["cmc_id"]): rank for rank, entry in enumerate(
            (e for e in load("chains")["entries"] if isinstance(e.get("cmc_id"), int)), start=1)}
        rank_file = Path(cls.tmp.name) / "market-rank.json"
        rank_file.write_text(json.dumps({"source": "CoinMarketCap", "as_of": "2026-01-01", "ranks": ranks}), encoding="utf-8")
        cls.site = sitedata.load(ROOT / "data", ROOT / "content", rank_file=rank_file)
        cls.pages = category_page.render(cls.site)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_pages_show_the_key_tech_the_note_and_the_links(self):
        custody = self.pages["custody.html"]
        self.assertIn('<p class="legend-note">', custody)
        self.assertIn("Key technology: MPC; MPC vendor named: <a href=\"mpc-wallets.html#row-silence-laboratories\">", custody)
        self.assertIn('<a href="exchanges.html#row-coinbase">', custody)
        self.assertIn('<a href="custody.html#row-coinbase-custody">', self.pages["exchanges.html"])
        self.assertIn('HSM named: <a href="hsm-kms.html#row-securosys">', self.pages["mpc-wallets.html"])
        self.assertIn("<th scope=\"col\" data-sortable>Chain support</th>", self.pages["hsm-kms.html"])

    def test_the_data_validates(self):
        errors = [p for p in self.site.validate() if p.severity == "error"]
        self.assertEqual(errors, [])

    def test_the_market_data_is_never_shown(self):
        page = self.pages["exchanges.html"]
        for word in ("DefiLlama", "CoinMarketCap", "rank"):
            self.assertNotIn(word, page)


if __name__ == "__main__":
    unittest.main()
