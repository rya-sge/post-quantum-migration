"""Permissioned ledgers page (N7): Canton stays on Blockchains (the person's decision, 12 Dec 2026) and the page
links to its row; Fabric has a row of its own (the maintainer, 22 Dec 2026) and GoQuorum is named as not yet
assessed, without a row or a level.

Fabric was in the same "not yet assessed" sentence as GoQuorum until 22 Dec 2026, and this file asserted that it
had no row. The maintainer reversed that on the review's evidence, which is read from Fabric's own code at a pinned
commit rather than from an announcement. What the file guards is unchanged in shape: each of the three platforms is
either a row or a named absence, and never both, so the page cannot say a thing twice or leave one unaccounted for.
"""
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

    def test_not_yet_assessed_note_names_quorum_without_a_row(self):
        note = [p for p in self.ledgers["intro"] if isinstance(p, str) and p.startswith("Not yet assessed")]
        self.assertEqual(len(note), 1)
        self.assertIn("GoQuorum", note[0])
        names = " ".join(e["name"] for e in self.ledgers["entries"])
        self.assertNotIn("Quorum", names)

    def test_fabric_has_a_row_and_is_no_longer_called_unassessed(self):
        fabric = [e for e in self.ledgers["entries"] if e["id"] == "fabric"]
        self.assertEqual(len(fabric), 1, "Fabric has one row on this page")
        self.assertEqual(fabric[0]["name"], "Hyperledger Fabric")
        self.assertEqual(set(fabric[0]["layers"]), set(self.ledgers["layers"]))
        note = [p for p in self.ledgers["intro"] if isinstance(p, str) and p.startswith("Not yet assessed")]
        self.assertNotIn("Fabric", note[0], "a platform is a row or a named absence, never both")


if __name__ == "__main__":
    unittest.main()
