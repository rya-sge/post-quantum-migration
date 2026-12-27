"""The Passkey authenticators category: security keys, platforms and password managers that hold passkeys (D442).

The page exists to answer one question a reader of a passkey-controlled account asks, and these tests guard the
two limits that keep its answer honest. A level here rates the authenticator alone: an account becomes post-quantum
only when the chain or contract that checks the passkey verifies ML-DSA too, and only when the site asked for
ML-DSA when the passkey was created. The notes must say both, and must say what "live" means here.
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

from pqsite import sitedata

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
CATEGORY_ID = "passkey-authenticators"
LAYERS = ["passkey-signing", "smart-card-keys", "attestation"]
CITED_LEVELS = ("production", "live", "partly-live", "testing", "planned", "research")
ABSENCE_LEVELS = ("none", "not-covered")
# The rows that carry a passkey controlling an account elsewhere on the site, which the category links back to.
PASSKEY_ACCOUNT_ROWS = {
    ("chains", "sui"), ("chains", "aptos"), ("chains", "starknet"), ("chains", "internet-computer"),
    ("chains", "tempo"), ("chains", "iota"), ("chains", "scroll"), ("chains", "alephium"), ("chains", "arcblock"),
    ("smart-wallets", "coinbase-smart-wallet"), ("software-wallets", "coinbase-wallet"),
}
SEARCHED = re.compile(r"\(searched \d{4}-\d{2}-\d{2}\)")


def read_json(relative: str):
    return json.loads((DATA_DIR / relative).read_text(encoding="utf-8"))


class PasskeyAuthenticatorsTest(unittest.TestCase):
    def setUp(self):
        self.category = read_json(f"categories/{CATEGORY_ID}.json")
        self.refs = {ref["id"] for ref in read_json(f"references/{CATEGORY_ID}.json")}
        self.entries = self.category["entries"]

    def test_registered_in_wallets_with_its_prefix_and_its_own_layers(self):
        self.assertIn(CATEGORY_ID, sitedata.CATEGORY_TITLES)
        self.assertEqual(sitedata.REFERENCE_PREFIXES[CATEGORY_ID], "PK")
        self.assertEqual(self.category["layers"], LAYERS)
        wallets = [members for key, _title, members in sitedata.CATEGORY_SECTIONS if key == "wallets"][0]
        self.assertEqual(wallets.index(CATEGORY_ID), wallets.index("smart-wallets") + 1)

    def test_every_row_has_every_layer(self):
        for entry in self.entries:
            with self.subTest(entry=entry["id"]):
                self.assertEqual(sorted(entry["layers"]), sorted(LAYERS))

    def test_a_cited_level_cites_a_reference_of_this_page_or_the_site(self):
        for entry in self.entries:
            for layer, cell in entry["layers"].items():
                if cell["level"] in CITED_LEVELS:
                    with self.subTest(entry=entry["id"], layer=layer):
                        self.assertTrue(cell["refs"], "a level above none needs a source")

    def test_an_absence_says_when_it_was_searched(self):
        for entry in self.entries:
            for layer, cell in entry["layers"].items():
                if cell["level"] == "none":
                    with self.subTest(entry=entry["id"], layer=layer):
                        self.assertRegex(cell["text"], SEARCHED)

    def test_smart_card_na_only_where_there_is_no_card_interface(self):
        """n/a on the smart-card layer is a statement that the product has no PIV or OpenPGP interface."""
        for entry in self.entries:
            cell = entry["layers"]["smart-card-keys"]
            if cell["level"] == "na":
                with self.subTest(entry=entry["id"]):
                    self.assertIn("Not applicable", cell["text"])

    def test_the_notes_carry_the_two_gates_and_the_downgrade(self):
        intro = " ".join(part if isinstance(part, str) else " ".join(part) for part in self.category["intro"])
        self.assertIn("[[std:rfc-9964]]", intro)
        self.assertIn("[[std:webauthn-3]]", intro)
        self.assertIn("never changes the level of a chain or wallet", intro)
        self.assertIn("fixed when it is created", intro)
        self.assertIn("not that a site or account using it is post-quantum", intro)

    def test_no_claim_about_browser_sync_linking(self):
        """Ruled 2026-12-27: the hybrid tunnel's linking to a synced browser was not analysed, so nothing is said."""
        text = json.dumps(self.category).lower()
        for phrase in ("sync link", "linked device", "browser sync"):
            with self.subTest(phrase=phrase):
                self.assertNotIn(phrase, text)

    def test_links_back_to_every_row_where_a_passkey_controls_an_account(self):
        links = {(link["category"], link["entry"]) for link in self.category["see_also"]["links"]}
        self.assertEqual(links, PASSKEY_ACCOUNT_ROWS)

    def test_every_reference_of_this_page_is_cited(self):
        text = json.dumps(self.category)
        for ref_id in self.refs:
            with self.subTest(ref=ref_id):
                self.assertIn(f"[[{ref_id}]]", text)


if __name__ == "__main__":
    unittest.main()
