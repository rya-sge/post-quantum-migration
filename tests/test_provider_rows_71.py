"""Provider rows of plan pq-provider-split-paths (#71): Fireblocks rewritten from CU-0038 (D9, D10), the Turnkey row
(D11), the Exchanges gaps and MEXC's EX-0028 (D13), the person's P3 level picks, and no transport placeholder.

Already pinned elsewhere, not repeated here: the Coinbase rows' see_also links and CU-0006 absent from Coinbase's
exchange row, and `fireblocks-trust` following Fireblocks on Keys and Chain support (tests/test_two_columns.py); the
"infrastructure gap" count against the Keys levels (test_two_columns.py); the form of every transport cell (`na`,
the exact `none` sentence, or a cited level) and the D5 check (tests/test_split_71.py).
"""

from __future__ import annotations

import json
import re
import tempfile
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import category as category_page
from tests import test_two_columns as two_columns

ROOT = Path(__file__).resolve().parents[1]
PROVIDER_PAGES = ("custody", "mpc-wallets", "exchanges", "hsm-kms", "enclaves", "software-kms")
# What a level above `planned` would claim; a row with no date is at most `planned` (D11).
ABOVE_PLANNED = {"production", "live", "partly-live", "testing"}
# A blockchain address of the kinds an exchange wallet holds (EVM, Bitcoin legacy and bech32, TRON).
ADDRESS = re.compile(r"\b(?:0x[0-9a-fA-F]{40}|bc1[02-9ac-hj-np-z]{11,71}|[13][1-9A-HJ-NP-Za-km-z]{25,34}|T[1-9A-HJ-NP-Za-km-z]{33})\b")
# Text a cell would hold if it were written before its research: a date or a word left to fill in.
PLACEHOLDER = re.compile(r"<date>|YYYY|\bTODO\b|\bTBD\b|\bFIXME\b|placeholder|not recorded|lorem ipsum|\.\.\.|…", re.IGNORECASE)


def entry(category: dict, entry_id: str) -> dict:
    return next(e for e in category["entries"] if e["id"] == entry_id)


def texts_citing(value: object, ref_id: str):
    """Every text of a JSON value that cites `ref_id`, by a `[[id]]` marker or by its object's `refs` list."""
    if isinstance(value, str):
        if f"[[{ref_id}]]" in value:
            yield value
    elif isinstance(value, list):
        for item in value:
            yield from texts_citing(item, ref_id)
    elif isinstance(value, dict):
        if isinstance(value.get("text"), str) and ref_id in value.get("refs", []):
            yield value["text"]
        for key, item in value.items():
            if key != "text" or ref_id not in value.get("refs", []):
                yield from texts_citing(item, ref_id)


class ProviderRowsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cats = {category_id: two_columns.load(category_id) for category_id in PROVIDER_PAGES}
        cls.refs = {
            ref["id"]: ref
            for name in ("custody", "exchanges", "enclaves")
            for ref in json.loads((ROOT / "data" / "references" / f"{name}.json").read_text(encoding="utf-8"))
        }

    def levels(self, category_id: str, entry_id: str) -> dict:
        return {layer: cell["level"] for layer, cell in entry(self.cats[category_id], entry_id)["layers"].items()}

    # plan #71 D9, US3: nothing cites CU-0038 for a trusted dealer or an on-chain multisig.
    def test_no_cu038_dealer_or_multisig_text(self):
        for category_id in ("mpc-wallets", "custody"):
            citing = list(texts_citing(self.cats[category_id], "CU-0038"))
            self.assertTrue(citing, category_id)
            for text in citing:
                with self.subTest(category=category_id, text=text[:60]):
                    self.assertNotRegex(text.casefold(), r"dealer|multisig")
        for category_id, entry_id in (("mpc-wallets", "fireblocks"), ("custody", "fireblocks-trust")):
            row = json.dumps(entry(self.cats[category_id], entry_id)).casefold()
            self.assertNotIn("dealer", row, entry_id)
            self.assertNotIn("multisig", row, entry_id)

    # plan #71 D9, D10: Fireblocks' three levels as rewritten from CU-0038, and the key backup detail (M6).
    def test_fireblocks_levels_and_backup_detail(self):
        self.assertEqual(self.levels("mpc-wallets", "fireblocks"),
                         {"keys": "planned", "chain-support": "planned", "transport": "planned"})
        fireblocks = entry(self.cats["mpc-wallets"], "fireblocks")
        self.assertEqual(fireblocks["layers"]["transport"]["refs"], ["CU-0038"])
        backup = [d for d in fireblocks["details"] if "key backup" in d["text"]]
        self.assertEqual(len(backup), 1)
        self.assertIn("API secrets", backup[0]["text"])
        self.assertEqual(backup[0]["refs"], ["CU-0038"])
        self.assertEqual(self.refs["CU-0038"]["accessed"], "2026-12-15")

    # plan #71 D10, log D77: the custody arm follows its platform on transport too (Keys and Chain support: test_two_columns).
    def test_fireblocks_trust_follows_on_transport(self):
        trust = entry(self.cats["custody"], "fireblocks-trust")["layers"]["transport"]
        platform = entry(self.cats["mpc-wallets"], "fireblocks")["layers"]["transport"]
        self.assertEqual(trust["level"], platform["level"])
        self.assertEqual(trust["refs"], platform["refs"])
        self.assertEqual(self.levels("custody", "fireblocks-trust")["chain-support"], "planned")

    # plan #71 D11, US3: the Turnkey row, planned on all three layers from its own post CU-0140, with no date.
    def test_turnkey_row(self):
        turnkey = entry(self.cats["mpc-wallets"], "turnkey")
        self.assertEqual(self.levels("mpc-wallets", "turnkey"),
                         {"keys": "planned", "chain-support": "planned", "transport": "planned"})
        for layer, cell in turnkey["layers"].items():
            self.assertEqual(cell["refs"], ["CU-0140"], layer)
            self.assertIn("[[CU-0140]]", cell["text"], layer)
        self.assertEqual((self.refs["CU-0140"]["publisher"], self.refs["CU-0140"]["kind"]), ("Turnkey", "official"))
        self.assertNotIn("date", turnkey["milestone"])
        self.assertIn("No date", turnkey["milestone"]["text"])
        self.assertIn("ML-KEM-1024", turnkey["layers"]["transport"]["text"])
        self.assertIn("ML-DSA-44", turnkey["layers"]["keys"]["text"])
        # Must not claim FN-DSA is a final FIPS (§10, C9).
        self.assertIn("not yet published", turnkey["layers"]["chain-support"]["text"])
        self.assertEqual(turnkey["enclaves"], ["aws-nitro-enclaves"])
        self.assertIn("aws-nitro-enclaves", {e["id"] for e in self.cats["enclaves"]["entries"]})

    # plan #71 P3 picks (C3, C4, C5, C13): Keys raised to planned.
    def test_keys_planned_picks(self):
        for category_id, entry_id in (("custody", "anchorage"), ("exchanges", "binance"),
                                      ("exchanges", "bybit"), ("exchanges", "coinbase")):
            self.assertEqual(self.levels(category_id, entry_id)["keys"], "planned", entry_id)

    # plan #71 P3 pick (C6): KuCoin's hybrid key exchange test is transport `testing`, its `uses` item too.
    def test_kucoin_transport_testing(self):
        kucoin = entry(self.cats["exchanges"], "kucoin")
        self.assertEqual(kucoin["layers"]["transport"]["level"], "testing")
        transport_uses = [u for u in kucoin["uses"] if u["purpose"] == "key exchange / transport"]
        self.assertEqual([u["status"] for u in transport_uses], ["testing"])
        self.assertEqual(kucoin["layers"]["keys"]["level"], "none")

    # plan #71 P3 picks (C7, C8a): Google Confidential Space, Keys planned and transport production from SE-0024 or SE-0025.
    def test_google_confidential_space_picks(self):
        cell = entry(self.cats["enclaves"], "google-confidential-space")["layers"]
        self.assertEqual(cell["keys"]["level"], "planned")
        self.assertEqual(cell["transport"]["level"], "production")
        self.assertTrue({"SE-0024", "SE-0025"} & set(cell["transport"]["refs"]))

    # plan #71 D45: CoreKMS (CU-0006) stays on the custody row; not cited anywhere on the Exchanges page.
    def test_cu006_absent_from_exchanges(self):
        text = (ROOT / "data" / "categories" / "exchanges.json").read_text(encoding="utf-8")
        self.assertNotIn("CU-0006", text)

    # plan #71 C13 picks: gap 1 counts 4 of the 19 and names the four exchanges whose Keys are planned.
    def test_exchanges_keys_gap_names_the_four(self):
        exchanges = self.cats["exchanges"]
        gap = next(g for g in exchanges["gaps"] if g.get("check") == "infrastructure gap")
        self.assertIn("4 of the 19 exchanges", gap["text"])
        planned = {e["name"] for e in exchanges["entries"] if e["layers"]["keys"]["level"] == "planned"}
        self.assertEqual(planned, {"Bitget", "Bybit", "Binance", "Coinbase"})
        for name in planned:
            self.assertIn(name, gap["text"])
        self.assertIn("custody row", gap["text"])  # Coinbase's CoreKMS plan is cited there, not here (D45)

    # plan #71 D13 (E15/GW), US4: the wallet-key exposure gap, its three sources, and no address.
    def test_exchanges_wallet_key_gap(self):
        exchanges = self.cats["exchanges"]
        gap = two_columns.gap_text(exchanges, "public keys are already public")
        item = next(g for g in exchanges["gaps"] if g["text"] == gap)
        self.assertEqual(set(item["refs"]), {"EX-0003", "EX-0030", "EX-0025", "EX-0029", "EX-0039", "EX-0034", "EX-0009"})
        for name in ("Binance", "Upbit", "Bybit", "Taproot"):
            self.assertIn(name, gap)
        for g in exchanges["gaps"]:
            self.assertIsNone(ADDRESS.search(g["text"]), g["text"][:60])
        self.assertIsNone(ADDRESS.search(json.dumps(exchanges["entries"])))

    # plan #71 D13 (C7), US4: the gap on what an exchange can migrate alone and what waits for each chain.
    def test_exchanges_own_systems_gap(self):
        gap = two_columns.gap_text(self.cats["exchanges"], "own systems post-quantum")
        self.assertIn("each blockchain", gap)
        self.assertIn("no classical key left", gap)
        self.assertIn("[[EX-0002]]", gap)
        self.assertIn("[[EX-0009]]", gap)

    # plan #71 C2: the Exchanges legend no longer says a key exchange does not protect logins.
    def test_exchanges_legend_without_logins(self):
        self.assertNotIn("login", json.dumps(self.cats["exchanges"]["legend_note"]).casefold())

    # plan #71 D13 (E6), US4: MEXC stays live and cites Abelian's pause post EX-0028 (kind x).
    def test_mexc_cites_ex028(self):
        cell = entry(self.cats["exchanges"], "mexc")["layers"]["chain-support"]
        self.assertEqual(cell["level"], "live")
        self.assertIn("EX-0028", cell["refs"])
        self.assertIn("[[EX-0028]]", cell["text"])
        self.assertRegex(cell["text"], r"no MEXC notice was found \(searched \d{4}-\d{2}-\d{2}\)")
        ref = self.refs["EX-0028"]
        self.assertEqual(ref["kind"], "x")
        self.assertIn("Abelian", ref["publisher"])
        self.assertEqual(ref["date"], "2026-12-03")

    # plan #71 §3 (no placeholder transport cells), D7: no transport text left to fill in, on any page.
    def test_no_transport_placeholder_in_data(self):
        for path in sorted((ROOT / "data" / "categories").glob("*.json")):
            category = json.loads(path.read_text(encoding="utf-8"))
            for row in category.get("entries", []):
                cell = row.get("layers", {}).get("transport")
                if cell is None:
                    continue
                with self.subTest(category=path.stem, entry=row["id"]):
                    self.assertTrue(cell["text"].strip())
                    self.assertIsNone(PLACEHOLDER.search(cell["text"]))
                    self.assertIsNone(PLACEHOLDER.search(cell.get("short", "")))


class ProviderRowsRenderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # The rank fixture of tests/test_two_columns.py: a cmc_id without a rank file is a build error (#D5).
        cls.tmp = tempfile.TemporaryDirectory()
        ranks = {str(e["cmc_id"]): rank for rank, e in enumerate(
            (e for e in two_columns.load("chains")["entries"] if isinstance(e.get("cmc_id"), int)), start=1)}
        rank_file = Path(cls.tmp.name) / "market-rank.json"
        rank_file.write_text(json.dumps({"source": "CoinMarketCap", "as_of": "2026-01-01", "ranks": ranks}), encoding="utf-8")
        cls.pages = category_page.render(sitedata.load(ROOT / "data", ROOT / "content", rank_file=rank_file))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    # plan #71 §3, US2: no provider page shows a cell as "not recorded", the render of a missing transport cell.
    def test_no_not_recorded_cell_on_provider_pages(self):
        for category_id in PROVIDER_PAGES:
            self.assertNotIn('<span class="muted">not recorded</span>', self.pages[f"{category_id}.html"], category_id)


if __name__ == "__main__":
    unittest.main()
