"""The staking & restaking category (N7, review §7) and the Linea chain row's link to its rollup-proofs row."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render.category import LAYER_LABELS, render

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
CITED_LEVELS = ("production", "live", "partly-live", "testing", "planned", "research")
PRIMARY_KINDS = ("official", "code", "x")
# Ethereum's validator-key EIPs and their references stay on Ethereum's chain row (log D45; plan #69 D20).
D20_MARKERS = ("eip-8483", "eip-8365", "CH-0141", "CH-0142")


def read_json(relative: str):
    return json.loads((DATA_DIR / relative).read_text(encoding="utf-8"))


class StakingTest(unittest.TestCase):
    def setUp(self):
        self.category = read_json("categories/staking.json")
        self.refs = {ref["id"]: ref for ref in read_json("references/staking.json")}

    def test_registered_with_its_prefix_and_layer_labels(self):
        self.assertIn("staking", sitedata.CATEGORY_TITLES)
        self.assertEqual(sitedata.REFERENCE_PREFIXES["staking"], "SK")
        # The third column, settled 2026-12-22: who holds the withdrawal address and so must act (D160).
        self.assertEqual(self.category["layers"], ["protocol", "staked", "registration"])
        for layer in self.category["layers"]:
            self.assertIn(layer, LAYER_LABELS)
        self.assertTrue(all(ref_id.startswith("SK-") for ref_id in self.refs))

    def test_a_cited_level_rests_on_a_primary_sk_reference(self):
        for entry in self.category["entries"]:
            for layer, cell in entry["layers"].items():
                with self.subTest(entry=entry["id"], layer=layer):
                    if cell["level"] in CITED_LEVELS:
                        kinds = {self.refs[ref_id]["kind"] for ref_id in cell["refs"] if ref_id in self.refs}
                        self.assertTrue(kinds & set(PRIMARY_KINDS))
                    else:
                        self.assertEqual(cell["level"], "none")
                        self.assertRegex(cell["text"], sitedata.SEARCHED_SUFFIX)

    def test_base_chain_facts_are_linked_not_repeated(self):
        """Q9/D45: Ethereum's validator-key EIPs and references stay on Ethereum's chain row."""
        links = {(link["category"], link["entry"]) for link in self.category["see_also"]["links"]}
        self.assertLessEqual({("chains", "ethereum"), ("chains", "bitcoin")}, links)
        text = json.dumps(self.category)
        for marker in D20_MARKERS:
            self.assertNotIn(marker, text)

    def test_the_rendered_page_never_cites_the_validator_key_eips(self):
        """pq-readability-hw-staking#D20: the staking page, with the rows and gaps of plan #69, cites none of them in
        any case (`EIP-8483` as prose too), nor do the staking references."""
        site = sitedata.load(DATA_DIR, ROOT / "content", rank_file=ROOT / "no-rank-file.json")
        page = render(site)["staking.html"].lower()
        refs_text = json.dumps(read_json("references/staking.json")).lower()
        for marker in D20_MARKERS:
            with self.subTest(marker=marker):
                self.assertNotIn(marker.lower(), page)
                self.assertNotIn(marker.lower(), refs_text)
                self.assertNotIn(marker.lower(), json.dumps(self.category).lower())

    def test_the_page_renders_the_linked_rows(self):
        site = sitedata.load(DATA_DIR, ROOT / "content", rank_file=ROOT / "no-rank-file.json")
        page = render(site)["staking.html"]
        self.assertIn('chains.html#row-ethereum', page)
        self.assertIn('chains.html#row-bitcoin', page)
        self.assertIn("Protocol keys &amp; contracts", page)


class LineaLinksTest(unittest.TestCase):
    def test_chain_and_rollup_rows_link_each_other(self):
        chain = next(e for e in read_json("categories/chains.json")["entries"] if e["id"] == "linea")
        rollup = next(e for e in read_json("categories/rollup-proofs.json")["entries"] if e["id"] == "linea")
        self.assertIn({"category": "rollup-proofs", "id": "linea"}, chain["see_also"])
        self.assertIn({"category": "chains", "id": "linea"}, rollup["see_also"])


if __name__ == "__main__":
    unittest.main()
