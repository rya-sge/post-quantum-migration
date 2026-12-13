"""Software key management & PKI page (D113): three columns, KM references, and the link from the HSM page."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from tests.test_checks_v2 import built_site

REPO_DIR = Path(__file__).resolve().parent.parent


def load(relative: str):
    return json.loads((REPO_DIR / relative).read_text(encoding="utf-8"))


class SoftwareKmsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.category = load("data/categories/software-kms.json")
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            built_site(out_dir)
            cls.page = (out_dir / "software-kms.html").read_text(encoding="utf-8")
            cls.hsm = (out_dir / "hsm-kms.html").read_text(encoding="utf-8")

    def test_three_columns(self):
        self.assertEqual(self.category["layers"], ["keys", "certificates", "transport"])
        for label in ("Keys (signing &amp; encryption)", "Certificates (PKI)", "TLS transport"):
            self.assertIn(label, self.page)

    def test_rows_are_the_decided_products(self):
        # D113: Vault and OpenBao first, then EJBCA and smallstep (coverage plan P2)
        self.assertEqual({entry["id"] for entry in self.category["entries"]}, {"hashicorp-vault", "openbao", "ejbca", "smallstep"})

    def test_rows_cite_only_km_references(self):
        known = {ref["id"] for ref in load("data/references/software-kms.json")}
        self.assertTrue(all(ref_id.startswith("KM-") for ref_id in known))
        for entry in self.category["entries"]:
            for layer in entry["layers"].values():
                self.assertTrue(set(layer["refs"]) <= known, entry["id"])

    def test_transport_cells_say_authentication_is_unchanged(self):
        for entry in self.category["entries"]:
            self.assertIn("authentication", entry["layers"]["transport"]["text"], entry["id"])

    def test_hsm_page_links_here_and_lists_no_vault_row(self):
        self.assertIn('href="software-kms.html#row-hashicorp-vault"', self.hsm)
        self.assertNotIn('<tr id="row-hashicorp-vault"', self.hsm)


if __name__ == "__main__":
    unittest.main()
