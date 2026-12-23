"""Gaps added in N7 (external review of 12 Dec 2026, section 6): the facts each gap sets side by side must
still hold in the data, so a gap cannot outlive the rows it rests on."""

import json
import re
import unittest
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def read(relative: str):
    return json.loads((DATA / relative).read_text(encoding="utf-8"))


def gap(gaps: list, needle: str) -> str:
    return next(item["text"] for item in gaps if needle in item["text"])


class GapsN7Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.chains = {entry["id"]: entry for entry in read("categories/chains.json")["entries"]}
        cls.chain_gaps = read("categories/chains.json")["gaps"]
        cls.cross = read("gaps.json")

    def test_consensus_without_a_plan_follows_the_levels(self):
        text = gap(self.chain_gaps, "Consensus without a plan")
        # Bittensor left the gap on 2026-12-19: ML-DSA-44 signs its block seals and finality votes
        # on mainnet from block 9,745,229, read from the chain rather than from the announcement.
        named = {"stellar": "Stellar", "stacks": "Stacks", "aptos": "Aptos",
                 "xrp-ledger": "XRP Ledger", "avalanche": "Avalanche"}
        for chain_id, name in named.items():
            with self.subTest(chain=chain_id):
                self.assertIn(name, text)
                layers = self.chains[chain_id]["layers"]
                self.assertIn(layers["consensus"]["level"], ("none", "planned"))
                self.assertNotIn(layers["accounts"]["level"], ("none", "na", "not-covered", "research"))
        # Monad's consensus moves to planned on the Monad Foundation's 9 Dec post (seat A of N7).
        self.assertNotIn("Monad", text)
        self.assertNotIn("Bittensor", text)

    def test_hash_based_schemes_are_on_no_hsm_row(self):
        text = gap(self.cross, "other hash-based schemes")
        for name in ("SHRINCS", "leanSPHINCS", "Ax", "Bonsai"):
            self.assertIn(name, text)
        for entry in read("categories/hsm-kms.json")["entries"]:
            schemes = set(entry.get("schemes", [])) | {use["scheme"] for use in entry.get("uses", [])}
            with self.subTest(hsm=entry["id"]):
                self.assertFalse({s for s in schemes if any(k in s for k in ("shrincs", "sphincs", "bonsai"))}
                                 | ({"ax"} & schemes))

    def test_key_derivation_drafts_are_called_drafts(self):
        text = gap(self.cross, "Deriving post-quantum keys")
        refs = {ref["id"]: ref for ref in read("references/chains.json")}
        for ref_id in ("CH-0230", "CH-0231", "CH-0232"):
            with self.subTest(ref=ref_id):
                self.assertIn(f"[[{ref_id}]]", text)
                self.assertIn("(Draft", refs[ref_id]["title"])
        self.assertIn("draft", text)

    def test_enclave_attestation_gap_matches_the_rows(self):
        category = read("categories/enclaves.json")
        rows = {entry["id"]: entry for entry in category["entries"]}
        text = gap(category["gaps"], "Attestation")
        for row_id in ("aws-nitro-enclaves", "azure-confidential-computing", "intel"):
            with self.subTest(row=row_id):
                self.assertEqual(rows[row_id]["layers"]["keys"]["level"], "none")
        # Plan #71 P3 (C7, C8): Google's 2028 roadmap names its Confidential Computing offerings, Confidential Space among them.
        google = rows["google-confidential-space"]["layers"]
        self.assertEqual(google["keys"]["level"], "planned")
        self.assertEqual(google["transport"]["level"], "production")
        self.assertIn("2028", text)
        self.assertEqual(rows["microchip"]["uses"][0]["purpose"], "attestation")
        self.assertIn("(searched 2026-12-11)", text)

    def test_finma_gap_names_chains_with_no_dated_milestone(self):
        # Log D157: Polkadot now has a dated target (2027-03), so the gap no longer names it; Dogecoin's accounts
        # are at research (a draft proposal), and the gap says so. Litecoin published a plan on 21 Dec 2026 that
        # names no scheme and no date, so the gap says that and not "has published no post-quantum plan": its
        # accounts stay at none because a deferral to an undecided upstream is not a plan.
        text = gap(read("categories/custody.json")["gaps"], "FINMA")
        undated, rest = text.split("no mainnet activation date", 1)[1].split(";", 1)
        for chain_id, name in (("cardano", "Cardano"), ("avalanche", "Avalanche"), ("tezos", "Tezos")):
            with self.subTest(chain=chain_id):
                self.assertIn(name, undated)
                self.assertNotIn("date", self.chains[chain_id]["milestone"])
        named = [chain_id for chain_id, row in self.chains.items() if re.search(rf"\b{re.escape(row['name'])}\b", undated)]
        self.assertEqual(sorted(named), ["avalanche", "cardano", "tezos"])  # every chain the gap calls undated, checked above
        with self.subTest(chain="polkadot"):
            self.assertIn("date", self.chains["polkadot"]["milestone"])
            self.assertNotIn("Polkadot", text)
        self.assertIn("Litecoin's plan of 21 Dec 2026 names no scheme and no date", rest)
        self.assertEqual(self.chains["litecoin"]["layers"]["accounts"]["level"], "none")
        self.assertIn("Dogecoin has only a draft proposal", rest)
        self.assertEqual(self.chains["dogecoin"]["layers"]["accounts"]["level"], "research")

    def test_privacy_hndl_gap_leaves_out_aztec(self):
        text = gap(read("categories/privacy-protocols.json")["gaps"], "Harvest-now-decrypt-later")
        for name in ("Aleo", "Canton", "Midnight"):
            self.assertIn(name, text)
        self.assertNotIn("Aztec", text)


if __name__ == "__main__":
    unittest.main()
