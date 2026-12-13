"""Second review (the person's choice, 2026-12-13): "In production" needs real use, not one demonstration account,
and opt-in schemes can reach it; the old "makes the scheme mandatory" clause is gone. NEAR accounts stay Live."""

from __future__ import annotations

import json
import re
import tempfile
import unittest
from pathlib import Path

from tests.test_checks_v2 import built_site

REPO_DIR = Path(__file__).resolve().parent.parent


class ReviewV2RulesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            built_site(out_dir)
            about = (out_dir / "about.html").read_text(encoding="utf-8")
        cls.about = re.sub(r"\s+", " ", about)

    def test_mandatory_clause_is_gone(self):
        self.assertNotIn("makes the scheme mandatory", self.about)

    def test_opt_in_and_real_use_rules_are_stated(self):
        self.assertIn("Opt-in is enough", self.about)
        self.assertIn("not a single demonstration account", self.about)

    def test_near_accounts_stay_live_with_the_reason(self):
        chains = json.loads((REPO_DIR / "data" / "categories" / "chains.json").read_text(encoding="utf-8"))
        near = next(entry for entry in chains["entries"] if entry["id"] == "near")["layers"]["accounts"]
        self.assertEqual(near["level"], "live")
        self.assertIn("no users or customers relying on these keys", near["text"])


class ReviewV2DataTest(unittest.TestCase):
    """The review's data points: sourced corrections that must not slip back."""

    @classmethod
    def setUpClass(cls):
        chains = json.loads((REPO_DIR / "data" / "categories" / "chains.json").read_text(encoding="utf-8"))
        cls.rows = {entry["id"]: entry for entry in chains["entries"]}

    def test_zcash_lists_its_shielded_spend_signatures(self):
        self.assertTrue({"redjubjub", "redpallas"} <= set(self.rows["zcash"]["today"]))

    def test_the_roadmap_is_not_said_to_call_jamtis_post_quantum(self):
        # The live roadmap lists "Seraphis codebase & Jamtis" as upcoming and never says post-quantum (2026-12-13).
        row = self.rows["monero"]
        texts = [row["layers"]["accounts"]["text"]] + [detail["text"] for detail in row["details"]]
        for text in texts:
            self.assertNotIn("described there as post-quantum", text)
            self.assertNotIn("Jamtis post-quantum addressing as in progress", text)

    def test_hsm_and_custody_rows_from_the_review(self):
        for category, ids in (("hsm-kms", {"marvell-liquidsecurity", "ibm-crypto-express", "alibaba-cloud-kms"}),
                              ("custody", {"ripple-custody", "fidelity-digital-assets", "sygnum"})):
            data = json.loads((REPO_DIR / "data" / "categories" / f"{category}.json").read_text(encoding="utf-8"))
            self.assertTrue(ids <= {entry["id"] for entry in data["entries"]}, category)

    def test_the_hsm_page_lists_only_hsm_providers(self):
        # The person's rule (2026-12-13): key-management software without an HSM of its own is not on the page.
        data = json.loads((REPO_DIR / "data" / "categories" / "hsm-kms.json").read_text(encoding="utf-8"))
        self.assertNotIn("hashicorp-vault", {entry["id"] for entry in data["entries"]})
        self.assertIn("not key-management software without one", data["intro"])


if __name__ == "__main__":
    unittest.main()
