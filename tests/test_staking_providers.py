"""The Staking providers category: the firms that operate validators for other people.

The page exists because of one asymmetry, and these tests guard it. A provider holds the
validator signing keys and not the withdrawal credentials, and post-quantum registration
(EIP-8483) is sent from the execution address in those credentials. So every row must say
who holds which key, and no row may claim a level it cannot earn today: the registration
contract is not on mainnet, so nothing here can pass Planned.
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render.category import LAYER_LABELS

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
CATEGORY_ID = "staking-providers"
LAYERS = ["validator-keys", "registration", "chain-support"]
CITED_LEVELS = ("production", "live", "partly-live", "testing", "planned", "research")
# Levels a row could reach before the registration contract is on mainnet (plan §3).
REACHABLE_LEVELS = ("none", "planned", "research", "na")


def read_json(relative: str):
    return json.loads((DATA_DIR / relative).read_text(encoding="utf-8"))


class StakingProvidersTest(unittest.TestCase):
    def setUp(self):
        self.category = read_json(f"categories/{CATEGORY_ID}.json")
        self.refs = {ref["id"] for ref in read_json(f"references/{CATEGORY_ID}.json")}
        self.entries = self.category["entries"]

    def test_registered_with_its_prefix_and_its_own_layers(self):
        self.assertIn(CATEGORY_ID, sitedata.CATEGORY_TITLES)
        self.assertEqual(sitedata.REFERENCE_PREFIXES[CATEGORY_ID], "SP")
        self.assertEqual(self.category["layers"], LAYERS)
        self.assertTrue(self.category["provider"])

    def test_every_layer_has_a_label_to_render(self):
        """A layer with no label renders as its own id; the two new ones need theirs."""
        for layer in LAYERS:
            with self.subTest(layer=layer):
                self.assertIn(layer, LAYER_LABELS)

    def test_the_five_rows_the_maintainer_settled(self):
        self.assertEqual([entry["id"] for entry in self.entries],
                         ["kiln", "figment", "everstake", "chorus-one", "blockdaemon"])

    def test_no_row_carries_a_country(self):
        """Ruled 2026-12-18: the country field ships on no row of this category, sourced or not.

        The CDN category carries one by a separate ruling; the asymmetry is deliberate.
        """
        for entry in self.entries:
            with self.subTest(entry=entry["id"]):
                self.assertNotIn("country", entry)
                self.assertNotIn("jurisdiction", entry)

    def test_every_cell_is_cited_or_a_dated_none(self):
        for entry in self.entries:
            for layer in LAYERS:
                with self.subTest(entry=entry["id"], layer=layer):
                    cell = entry["layers"][layer]
                    if cell["level"] in CITED_LEVELS:
                        cited = set(cell.get("refs", [])) | set(sitedata.REF_MARKER.findall(cell["text"]))
                        self.assertTrue(cited & self.refs, "a cited level needs an SP- reference")
                    else:
                        self.assertEqual(cell["level"], "none")
                        self.assertRegex(cell["text"], sitedata.SEARCHED_SUFFIX)

    def test_no_row_claims_a_level_registration_cannot_reach_yet(self):
        """EIP-8483's predeploy is not on mainnet, so no row can be live or in production."""
        for entry in self.entries:
            for layer in LAYERS:
                with self.subTest(entry=entry["id"], layer=layer):
                    self.assertIn(entry["layers"][layer]["level"], REACHABLE_LEVELS)

    def test_the_registration_cell_says_who_holds_the_withdrawal_key(self):
        """The spine of the page: a row that does not name withdrawal control says nothing."""
        for entry in self.entries:
            with self.subTest(entry=entry["id"]):
                text = entry["layers"]["registration"]["text"].lower()
                self.assertTrue(any(word in text for word in ("withdrawal", "custodian")),
                                "the registration cell names the withdrawal address or the custodian")

    def test_the_intro_states_the_boundary_with_the_staking_protocols(self):
        """The maintainer has objected twice to repetition between pages, so the page says
        why Lido is on one page and Kiln on another, as custody.json does for DFNS."""
        intro = " ".join(line for line in self.category["intro"] if isinstance(line, str))
        self.assertIn("Staking & restaking", intro)
        self.assertIn("Lido", intro)
        self.assertIn("Blockdaemon", intro)

    def test_blockdaemon_has_a_row_on_both_pages_and_they_link_each_other(self):
        """The maintainer reversed the DFNS arrangement (2026-12-22): the MPC & wallet infrastructure page has
        no `validator-keys` column, so Blockdaemon's dated validator-key commitment had no home there. It now
        has a row on each page, each row linking the other, with the fact stated once (D45).
        """
        row = next(entry for entry in self.entries if entry["id"] == "blockdaemon")
        mpc = {entry["id"]: entry for entry in read_json("categories/mpc-wallets.json")["entries"]}
        self.assertIn("blockdaemon", mpc)
        self.assertIn({"category": "mpc-wallets", "id": "blockdaemon"}, row["see_also"])
        self.assertIn({"category": CATEGORY_ID, "id": "blockdaemon"}, mpc["blockdaemon"]["see_also"])
        # The validator-key upgrade is this page's fact; the MPC row keeps the threshold, transport and
        # enclave work and no longer restates it.
        self.assertIn("validator key upgrades", row["layers"]["validator-keys"]["text"])
        self.assertNotIn("validator key upgrades", json.dumps(mpc["blockdaemon"]))
        self.assertNotIn("validator-keys", mpc["blockdaemon"]["layers"])

    def test_no_custody_model_is_claimed_without_a_source(self):
        """The fault the plan caught in its own work: "non-custodial" asserted on bare prose.

        Every row that uses the word in a layer cell cites a reference in that cell, so the
        claim is the firm's own and not the page's.
        """
        for entry in self.entries:
            for layer in LAYERS:
                cell = entry["layers"][layer]
                if "custodial" not in cell["text"].lower():
                    continue
                with self.subTest(entry=entry["id"], layer=layer):
                    cited = set(cell.get("refs", [])) | set(sitedata.REF_MARKER.findall(cell["text"]))
                    self.assertTrue(cited & self.refs)

    def test_every_reference_carries_a_publisher_and_an_access_date(self):
        """Two dates on a reference: the source's own, which may be empty when the page is
        undated, and the day it was read, which never is."""
        for ref in read_json(f"references/{CATEGORY_ID}.json"):
            with self.subTest(ref=ref["id"]):
                self.assertTrue(ref.get("publisher"))
                # The four firms of the first pass were read on one day; Blockdaemon's page was read on the
                # day its row was added (2026-12-22).
                self.assertIn(ref["accessed"], {"2026-12-19", "2026-12-22"})
                self.assertIn("date", ref)

    def test_no_reference_points_at_a_host_the_run_may_not_fetch(self):
        for ref in read_json(f"references/{CATEGORY_ID}.json"):
            with self.subTest(ref=ref["id"]):
                self.assertNotIn("iacr.org", ref["url"])
                self.assertNotIn("xdc.network", ref["url"])

    def test_the_page_is_in_the_sitemap(self):
        sitemap = (ROOT / "docs" / "sitemap.xml").read_text(encoding="utf-8")
        self.assertIn(f"{CATEGORY_ID}.html", sitemap)


if __name__ == "__main__":
    unittest.main()
