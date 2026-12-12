"""Permissioned ledgers page (N7): Canton stays on Blockchains (the person's decision, 12 Dec 2026),
the page links to its row, and Fabric and GoQuorum are named as not yet assessed, without a row or level."""
import json
import unittest
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def _load(name):
    return json.loads((DATA / "categories" / f"{name}.json").read_text(encoding="utf-8"))


class PermissionedLedgersTest(unittest.TestCase):
    def setUp(self):
        self.chains = _load("chains")
        self.ledgers = _load("permissioned-ledgers")

    def test_canton_is_on_blockchains_only(self):
        self.assertIn("canton", [e["id"] for e in self.chains["entries"]])
        self.assertNotIn("canton", [e["id"] for e in self.ledgers["entries"]])

    def test_page_links_cantons_chain_row(self):
        links = self.ledgers["see_also"]["links"]
        self.assertIn({"category": "chains", "entry": "canton"}, links)

    def test_not_yet_assessed_note_names_fabric_and_quorum_without_rows(self):
        note = [p for p in self.ledgers["intro"] if isinstance(p, str) and p.startswith("Not yet assessed")]
        self.assertEqual(len(note), 1)
        self.assertIn("Hyperledger Fabric", note[0])
        self.assertIn("GoQuorum", note[0])
        names = " ".join(e["name"] for e in self.ledgers["entries"])
        self.assertNotIn("Fabric", names)
        self.assertNotIn("Quorum", names)


if __name__ == "__main__":
    unittest.main()
