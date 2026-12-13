"""The secure enclaves & secure elements category (pq-roadmap-site-v3, US19, D48)."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from pqsite import sitedata

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
CITED_LEVELS = ("production", "live", "partly-live", "testing", "planned", "research")


def read_json(relative: str):
    return json.loads((DATA_DIR / relative).read_text(encoding="utf-8"))


class EnclavesTest(unittest.TestCase):
    def setUp(self):
        self.category = read_json("categories/enclaves.json")
        self.refs = {ref["id"] for ref in read_json("references/enclaves.json")}

    def test_registered_with_its_prefix(self):
        self.assertIn("enclaves", sitedata.CATEGORY_TITLES)
        self.assertEqual(sitedata.REFERENCE_PREFIXES["enclaves"], "SE")
        self.assertEqual(self.category["layers"], ["infrastructure", "chain-support"])

    def test_infrastructure_is_cited_or_a_dated_none(self):
        for entry in self.category["entries"]:
            with self.subTest(entry=entry["id"]):
                cell = entry["layers"]["infrastructure"]
                if cell["level"] in CITED_LEVELS:
                    cited = set(cell.get("refs", [])) | set(sitedata.REF_MARKER.findall(cell["text"]))
                    self.assertTrue(cited & self.refs, "a cited level needs an SE- reference")
                else:
                    self.assertEqual(cell["level"], "none")
                    self.assertRegex(cell["text"], sitedata.SEARCHED_SUFFIX)

    def test_chain_support_is_na(self):
        for entry in self.category["entries"]:
            with self.subTest(entry=entry["id"]):
                self.assertEqual(entry["layers"]["chain-support"]["level"], "na")

    def test_hardware_wallet_enclave_links_resolve(self):
        enclave_ids = {entry["id"] for entry in self.category["entries"]}
        for entry in read_json("categories/hardware-wallets.json")["entries"]:
            for enclave_id in entry.get("enclaves", []):
                with self.subTest(wallet=entry["id"], enclave=enclave_id):
                    self.assertIn(enclave_id, enclave_ids)


if __name__ == "__main__":
    unittest.main()
